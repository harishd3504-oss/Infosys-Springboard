import os
import time
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy import text

from app.config import settings
from app.database import Base, engine, SessionLocal
from app.middleware.rate_limiter import DistributedRateLimitMiddleware
from app.routes import (
    auth, dashboard, assessment, learning_path, lessons, quiz, 
    voice, progress, recommendations, tutor, admin, notifications, 
    official_learning, learning_plans, reports
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure uploads directory exists
os.makedirs(os.path.join(os.getcwd(), "uploads", "avatars"), exist_ok=True)

# Initialize FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Sahaayak - Production-ready AI-powered literacy learning platform API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Mount static uploads
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


# ── Production Security Headers Middleware with Strict Content-Security-Policy ──
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Strict Content-Security-Policy
        csp_policy = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdnjs.cloudflare.com; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com data:; "
            "img-src 'self' data: blob: https:; "
            "media-src 'self' data: blob:; "
            "connect-src 'self' https://api.sarvam.ai http://localhost:8000 http://127.0.0.1:8000 http://localhost:5000 http://127.0.0.1:5000 ws: wss:; "
            "frame-ancestors 'none'; "
            "form-action 'self'; "
            "base-uri 'self'; "
            "object-src 'none';"
        )
        
        response.headers["Content-Security-Policy"] = csp_policy
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(self), geolocation=()"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        # Remove revealing server header if present
        if "server" in response.headers:
            del response.headers["server"]
        return response

app.add_middleware(SecurityHeadersMiddleware)

# ── Distributed Rate Limiting Middleware (Redis + In-Memory Fallback) ────────
app.add_middleware(DistributedRateLimitMiddleware)

# ── CORS Configuration for Frontend ──────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
    expose_headers=["X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset"],
)

# ── Register API Routers ─────────────────────────────────────────────────────
routers = [
    auth.router,
    dashboard.router,
    assessment.router,
    learning_path.router,
    lessons.router,
    quiz.router,
    voice.router,
    progress.router,
    recommendations.router,
    tutor.router,
    admin.router,
    notifications.router,
    official_learning.router,
    learning_plans.router,
    reports.router
]

for r in routers:
    # Direct mount (e.g. /auth/login)
    app.include_router(r)
    # /api prefixed mount (e.g. /api/auth/login) for clients expecting /api base
    app.include_router(r, prefix="/api")


@app.on_event("startup")
def startup_event():
    logger.info("Initializing database tables...")
    try:
        Base.metadata.create_all(bind=engine)
        # Ensure new columns exist on users table
        with engine.connect() as conn:
            try:
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS profile_picture TEXT"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS profile_photo TEXT"))
                conn.commit()
            except Exception as mig_err:
                logger.warning(f"Column migration check: {mig_err}")
        logger.info("Database tables verified / created successfully.")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
    
    # Auto seed initial database data if empty
    try:
        from seed_data import seed_initial_data
        db = SessionLocal()
        seed_initial_data(db)
        db.close()
        logger.info("Initial data check / seeding completed.")
    except Exception as e:
        logger.warning(f"Auto-seeding check: {e}")


@app.get("/")
@app.get("/api")
def root():
    return {
        "status": "online",
        "app": settings.PROJECT_NAME,
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/health")
@app.get("/api/health")
def health_check():
    return {"status": "healthy"}
