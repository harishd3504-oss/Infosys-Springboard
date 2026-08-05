import time
from fastapi import HTTPException, Request, status

class SimpleRateLimiter:
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.history = {}

    def check_rate_limit(self, request: Request):
        client_ip = request.client.host if request.client else "127.0.0.1"
        now = time.time()
        
        # Clean history older than 60s
        if client_ip in self.history:
            self.history[client_ip] = [t for t in self.history[client_ip] if now - t < 60]
        else:
            self.history[client_ip] = []

        if len(self.history[client_ip]) >= self.requests_per_minute:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again in a minute."
            )

        self.history[client_ip].append(now)

rate_limiter = SimpleRateLimiter(requests_per_minute=100)
