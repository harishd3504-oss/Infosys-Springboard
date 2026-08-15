from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import Base, engine, SessionLocal
from app.routes import (
    auth, dashboard, assessment, learning_path, lessons, quiz, 
    voice, progress, recommendations, tutor, admin, notifications, 
    official_learning, learning_plans
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Sahaayak - Production-ready AI-powered literacy learning platform API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for React Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
    learning_plans.router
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
