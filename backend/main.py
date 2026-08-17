import os
from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session
from starlette.middleware.base import BaseHTTPMiddleware
import time
import re

from database import engine, get_db, Base
import models, schemas, auth, crud, speech_analyzer, sarvam_service, seed

# Ensure database tables exist and are seeded
Base.metadata.create_all(bind=engine)
seed.seed_database()

app = FastAPI(
    title="BhashaVibe API - AI Indian Language Literacy Platform",
    description="Backend API powered by Sarvam AI for accent analysis, pronunciation scoring, JWT auth, and gamification.",
    version="1.0.0",
    # Disable docs in production (toggle via env)
    docs_url="/docs" if os.getenv("ENABLE_DOCS", "true").lower() == "true" else None,
    redoc_url="/redoc" if os.getenv("ENABLE_DOCS", "true").lower() == "true" else None,
)


# ── Security Headers Middleware ──────────────────────────────────────────────
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(self), geolocation=()"
        # Remove server header
        if "server" in response.headers:
            del response.headers["server"]
        return response

app.add_middleware(SecurityHeadersMiddleware)


# ── Simple In-Memory Rate Limiter ────────────────────────────────────────────
_rate_limit_store: dict = {}
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_MAX_AUTH = 15  # max auth requests per minute per IP
RATE_LIMIT_MAX_GENERAL = 120  # max general requests per minute per IP

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        path = request.url.path

        # Determine limit based on path
        is_auth = "/auth/" in path
        max_requests = RATE_LIMIT_MAX_AUTH if is_auth else RATE_LIMIT_MAX_GENERAL
        key = f"{client_ip}:{'auth' if is_auth else 'general'}"

        # Clean old entries
        if key in _rate_limit_store:
            _rate_limit_store[key] = [t for t in _rate_limit_store[key] if now - t < RATE_LIMIT_WINDOW]
        else:
            _rate_limit_store[key] = []

        if len(_rate_limit_store[key]) >= max_requests:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Please try again later."},
                headers={"Retry-After": str(RATE_LIMIT_WINDOW)}
            )

        _rate_limit_store[key].append(now)
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(max_requests)
        response.headers["X-RateLimit-Remaining"] = str(max(0, max_requests - len(_rate_limit_store[key])))
        return response

app.add_middleware(RateLimitMiddleware)


# ── CORS Configuration (Tightened) ───────────────────────────────────────────
ALLOWED_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
    expose_headers=["X-RateLimit-Limit", "X-RateLimit-Remaining"],
)


# ── Input Sanitization Helpers ───────────────────────────────────────────────
def sanitize_string(value: str, max_length: int = 500) -> str:
    """Strip dangerous HTML/script tags and enforce max length."""
    if not value:
        return value
    value = value.strip()[:max_length]
    # Remove script tags
    value = re.sub(r'<script[^>]*>.*?</script>', '', value, flags=re.IGNORECASE | re.DOTALL)
    # Remove HTML tags
    value = re.sub(r'<[^>]+>', '', value)
    return value


# ================= AUTHENTICATION ENDPOINTS ================= #

@app.post("/api/auth/register", response_model=schemas.Token)
def register(user_data: schemas.UserRegister, db: Session = Depends(get_db)):
    # Sanitize inputs
    user_data.email = sanitize_string(user_data.email, 255)
    user_data.username = sanitize_string(user_data.username, 100)
    if user_data.full_name:
        user_data.full_name = sanitize_string(user_data.full_name, 200)

    # Validate email format
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', user_data.email):
        raise HTTPException(status_code=400, detail="Invalid email format")

    # Validate password strength
    if len(user_data.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    if crud.get_user_by_email(db, user_data.email):
        raise HTTPException(status_code=400, detail="Email is already registered")
    if crud.get_user_by_username(db, user_data.username):
        raise HTTPException(status_code=400, detail="Username is already taken")

    user = crud.create_user(db, user_data)
    token = auth.create_access_token({"sub": user.id})
    return schemas.Token(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        username=user.username,
        email=user.email
    )

@app.post("/api/auth/login", response_model=schemas.Token)
def login(login_data: schemas.UserLogin, db: Session = Depends(get_db)):
    # Sanitize input
    login_data.username_or_email = sanitize_string(login_data.username_or_email, 255)

    user = crud.get_user_by_username(db, login_data.username_or_email)
    if not user:
        user = crud.get_user_by_email(db, login_data.username_or_email)

    if not user or not auth.verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username/email or password")

    token = auth.create_access_token({"sub": user.id})
    return schemas.Token(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        username=user.username,
        email=user.email
    )

@app.get("/api/auth/me", response_model=schemas.ProfileResponse)
def get_current_user_profile(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    profile = crud.get_user_profile(db, current_user.id)
    return schemas.ProfileResponse(
        user_id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        full_name=profile.full_name,
        selected_language=profile.selected_language,
        level_tier=profile.level_tier,
        xp=profile.xp,
        streak_days=profile.streak_days,
        avatar_emoji=profile.avatar_emoji or "🚀"
    )

@app.put("/api/profile/update", response_model=schemas.ProfileResponse)
def update_profile(
    update_data: schemas.ProfileUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Sanitize inputs
    if update_data.full_name:
        update_data.full_name = sanitize_string(update_data.full_name, 200)
    if update_data.selected_language:
        # Whitelist valid languages
        valid_languages = {"English", "Hindi", "Tamil", "Telugu", "Kannada", "Malayalam", "Marathi", "Gujarati", "Bengali", "Punjabi"}
        if update_data.selected_language not in valid_languages:
            raise HTTPException(status_code=400, detail="Unsupported language selection")
    if update_data.avatar_emoji:
        update_data.avatar_emoji = update_data.avatar_emoji[:10]  # Limit emoji length

    profile = crud.update_user_profile(db, current_user.id, update_data)
    return schemas.ProfileResponse(
        user_id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        full_name=profile.full_name,
        selected_language=profile.selected_language,
        level_tier=profile.level_tier,
        xp=profile.xp,
        streak_days=profile.streak_days,
        avatar_emoji=profile.avatar_emoji or "🚀"
    )

# ================= INITIAL ASSESSMENT & LEARNING PATH ================= #

@app.get("/api/assessments/initial/{language}")
def get_diagnostic_questions(language: str, db: Session = Depends(get_db)):
    # Validate language parameter
    language = sanitize_string(language, 50)
    questions = crud.get_initial_assessments(db, language)
    return questions

@app.post("/api/assessments/submit", response_model=schemas.AssessmentResult)
def submit_diagnostic(
    submission: schemas.AssessmentSubmission,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.evaluate_initial_assessment(db, current_user.id, submission)

@app.get("/api/learning-path")
def get_learning_path(
    language: str = "Hindi",
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    language = sanitize_string(language, 50)
    return crud.get_lessons_by_language(db, current_user.id, language)

@app.post("/api/lessons/{lesson_id}/complete")
def complete_lesson_endpoint(
    lesson_id: int,
    req: schemas.LessonSubmitRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Validate score range
    if req.score < 0 or req.score > 100:
        raise HTTPException(status_code=400, detail="Score must be between 0 and 100")
    return crud.complete_lesson(db, current_user.id, lesson_id, req.score)

# ================= SARVAM SPEECH & ACCENT ANALYSIS ================= #

@app.post("/api/speech/analyze", response_model=schemas.SpeechAnalysisResponse)
async def analyze_voice(
    req: schemas.SpeechAnalysisRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Validate audio_base64 size (max ~5MB base64)
    if req.audio_base64 and len(req.audio_base64) > 7_000_000:
        raise HTTPException(status_code=400, detail="Audio data too large (max 5MB)")
    analysis = await speech_analyzer.analyze_speech(req)
    crud.save_speaking_record(db, current_user.id, analysis, req.language)
    return analysis

# ================= SARVAM AI TUTOR DIALOGUE ================= #

@app.post("/api/tutor/chat", response_model=schemas.TutorChatResponse)
async def chat_tutor(
    req: schemas.TutorChatRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Sanitize user message
    req.message = sanitize_string(req.message, 2000)
    profile = crud.get_user_profile(db, current_user.id)
    level = profile.level_tier if profile else "Beginner"
    return await sarvam_service.chat_with_sarvam_tutor(req.message, req.language, level)

# ================= GAMIFICATION & LEADERBOARD ================= #

@app.get("/api/gamification/leaderboard")
def get_leaderboard_endpoint(db: Session = Depends(get_db)):
    return crud.get_leaderboard(db)

@app.get("/api/gamification/badges")
def get_badges_endpoint(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.get_user_achievements(db, current_user.id)


# ── Global Exception Handler (prevent stack trace leaks) ─────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Log the full error server-side
    import traceback
    traceback.print_exc()
    # Return sanitized error to client
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again later."}
    )


# Serve Frontend static files
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/")
def read_root():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "BhashaVibe API server is running. Access /docs for API documentation."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
