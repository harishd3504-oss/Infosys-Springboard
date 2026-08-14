from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import Base, engine, SessionLocal
from app.routes import (
    auth, dashboard, assessment, learning_path, lessons, quiz, voice, progress, recommendations, tutor, admin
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
    allow_origins=["*"],  # Adjust for production domains as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(assessment.router)
app.include_router(learning_path.router)
app.include_router(lessons.router)
app.include_router(quiz.router)
app.include_router(voice.router)
app.include_router(progress.router)
app.include_router(recommendations.router)
app.include_router(tutor.router)
app.include_router(admin.router)

@app.on_event("startup")
def startup_event():
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")
    
    # Auto seed initial database data if empty
    try:
        from seed_data import seed_initial_data
        db = SessionLocal()
        seed_initial_data(db)
        db.close()
    except Exception as e:
        logger.warning(f"Auto-seeding skipped or failed: {e}")

@app.get("/")
def root():
    return {
        "status": "online",
        "app": settings.PROJECT_NAME,
        "version": "1.0.0",
        "documentation": "/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
