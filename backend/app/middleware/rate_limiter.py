import time
import uuid
import logging
from typing import Tuple, Optional
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)

# Attempt to import redis
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    redis = None
    REDIS_AVAILABLE = False


class DistributedRateLimiter:
    """
    High-performance distributed rate limiter supporting Redis sorted sets (sliding window)
    for horizontal multi-instance deployments, with automatic zero-downtime fallback to
    in-memory sliding window when Redis is unavailable.
    """

    def __init__(
        self,
        redis_url: Optional[str] = None,
        default_window: int = 60,
        auth_limit: int = 20,
        general_limit: int = 180,
    ):
        self.default_window = default_window
        self.auth_limit = auth_limit
        self.general_limit = general_limit
        self.redis_client = None
        self._memory_store = {}
        self.using_redis = False

        if REDIS_AVAILABLE and redis_url:
            try:
                client = redis.from_url(
                    redis_url,
                    socket_connect_timeout=1.0,
                    socket_timeout=1.0,
                    decode_responses=True
                )
                client.ping()
                self.redis_client = client
                self.using_redis = True
                logger.info("✅ Connected to Redis for Distributed Rate Limiting.")
            except Exception as e:
                logger.warning(f"⚠️ Redis connection failed ({e}). Falling back to in-memory sliding window rate limiter.")
                self.redis_client = None
                self.using_redis = False

    def _get_client_identifier(self, request: Request) -> str:
        """Extract client identifier from forwarded headers or direct connection."""
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            ip = forwarded.split(",")[0].strip()
        else:
            ip = request.client.host if request.client else "127.0.0.1"
        return ip

    def is_rate_limited(
        self,
        key: str,
        max_requests: int,
        window_seconds: int
    ) -> Tuple[bool, int, int, int]:
        """
        Check rate limit for a given key.
        Returns:
            allowed (bool): True if request is allowed, False if exceeded.
            limit (int): Max requests in window.
            remaining (int): Requests remaining in current window.
            retry_after (int): Seconds until rate limit window clears.
        """
        now = time.time()

        # 1. Try Redis sliding window if available
        if self.using_redis and self.redis_client:
            try:
                redis_key = f"ratelimit:{key}"
                pipe = self.redis_client.pipeline()
                # Clear timestamps older than window
                pipe.zremrangebyscore(redis_key, 0, now - window_seconds)
                # Count current timestamps in window
                pipe.zcard(redis_key)
                # Add current request timestamp
                req_id = f"{now}:{uuid.uuid4().hex[:6]}"
                pipe.zadd(redis_key, {req_id: now})
                # Set TTL
                pipe.expire(redis_key, window_seconds * 2)
                results = pipe.execute()

                current_count = results[1]  # zcard before adding current request

                if current_count >= max_requests:
                    # Exceeded limit: remove the newly added request timestamp
                    self.redis_client.zrem(redis_key, req_id)
                    return False, max_requests, 0, window_seconds

                remaining = max(0, max_requests - (current_count + 1))
                return True, max_requests, remaining, window_seconds

            except Exception as e:
                # Log redis error and fallback to memory store
                logger.warning(f"Redis rate limiter check error ({e}), using memory fallback.")
                self.using_redis = False

        # 2. In-Memory Sliding Window Fallback
        if key not in self._memory_store:
            self._memory_store[key] = []

        # Remove expired timestamps
        self._memory_store[key] = [t for t in self._memory_store[key] if now - t < window_seconds]
        current_count = len(self._memory_store[key])

        if current_count >= max_requests:
            return False, max_requests, 0, window_seconds

        self._memory_store[key].append(now)
        remaining = max(0, max_requests - len(self._memory_store[key]))
        return True, max_requests, remaining, window_seconds


# Global instance initialized from settings
def get_rate_limiter() -> DistributedRateLimiter:
    from app.config import settings
    redis_url = settings.REDIS_URL if settings.ENABLE_REDIS_RATE_LIMIT else None
    return DistributedRateLimiter(
        redis_url=redis_url,
        default_window=settings.RATE_LIMIT_WINDOW_SECONDS,
        auth_limit=settings.RATE_LIMIT_AUTH_MAX,
        general_limit=settings.RATE_LIMIT_GENERAL_MAX,
    )

rate_limiter = get_rate_limiter()


class DistributedRateLimitMiddleware(BaseHTTPMiddleware):
    """
    FastAPI HTTP middleware enforcing distributed rate limits with standard HTTP response headers:
    - X-RateLimit-Limit
    - X-RateLimit-Remaining
    - X-RateLimit-Reset
    - Retry-After (on 429)
    """

    async def dispatch(self, request: Request, call_next):
        # Exclude static assets or docs from strict auth rate limiting
        path = request.url.path
        if path.startswith("/uploads/") or path.startswith("/static/"):
            return await call_next(request)

        client_ip = rate_limiter._get_client_identifier(request)
        is_auth = any(auth_endpoint in path for auth_endpoint in ["/auth/login", "/auth/register", "/auth/refresh"])

        max_req = rate_limiter.auth_limit if is_auth else rate_limiter.general_limit
        window = rate_limiter.default_window
        tier = "auth" if is_auth else "general"
        key = f"{client_ip}:{tier}"

        allowed, limit, remaining, retry_after = rate_limiter.is_rate_limited(key, max_req, window)

        if not allowed:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "detail": "Too many requests. Please slow down and try again.",
                    "retry_after_seconds": retry_after
                },
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(int(time.time() + retry_after))
                }
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(int(time.time() + retry_after))
        return response
