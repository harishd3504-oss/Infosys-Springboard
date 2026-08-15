import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from app.config import settings
from app.database import Base, engine, SessionLocal
import os
from fastapi.staticfiles import StaticFiles
from app.routes import (
    auth, dashboard, assessment, learning_path, lessons, quiz, 
    voice, progress, recommendations, tutor, admin, notifications, 
    official_learning, learning_plans, reports
)
import logging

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

# --- In-Memory Rate Limiting & Security Headers ---
_rate_limit_store: dict = {}
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_MAX_AUTH = 20  # max auth requests per min per IP
RATE_LIMIT_MAX_GENERAL = 180  # max general requests per min per IP

@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    path = request.url.path

    is_auth = "/auth/login" in path or "/auth/register" in path
    max_req = RATE_LIMIT_MAX_AUTH if is_auth else RATE_LIMIT_MAX_GENERAL
    key = f"{client_ip}:{'auth' if is_auth else 'general'}"

    if key in _rate_limit_store:
        _rate_limit_store[key] = [t for t in _rate_limit_store[key] if now - t < RATE_LIMIT_WINDOW]
    else:
        _rate_limit_store[key] = []

    if len(_rate_limit_store[key]) >= max_req:
        return JSONResponse(
            status_code=429,
            content={"detail": "Too many requests. Please slow down and try again."},
            headers={"Retry-After": str(RATE_LIMIT_WINDOW)}
        )

    _rate_limit_store[key].append(now)
    response = await call_next(request)
    
    # Inject Security Headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(self), geolocation=()"
    response.headers["X-RateLimit-Limit"] = str(max_req)
    response.headers["X-RateLimit-Remaining"] = str(max(0, max_req - len(_rate_limit_store[key])))
    return response


# Enable CORS for React Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
    expose_headers=["X-RateLimit-Limit", "X-RateLimit-Remaining"],
)


# Register API Routers directly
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

from sqlalchemy import text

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
