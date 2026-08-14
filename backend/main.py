import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import engine, get_db, Base
import models, schemas, auth, crud, speech_analyzer, sarvam_service, seed

# Ensure database tables exist and are seeded
Base.metadata.create_all(bind=engine)
seed.seed_database()

app = FastAPI(
    title="BhashaVibe API - AI Indian Language Literacy Platform",
    description="Backend API powered by Sarvam AI for accent analysis, pronunciation scoring, JWT auth, and gamification.",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= AUTHENTICATION ENDPOINTS ================= #

@app.post("/api/auth/register", response_model=schemas.Token)
def register(user_data: schemas.UserRegister, db: Session = Depends(get_db)):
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
    return crud.get_lessons_by_language(db, current_user.id, language)

@app.post("/api/lessons/{lesson_id}/complete")
def complete_lesson_endpoint(
    lesson_id: int,
    req: schemas.LessonSubmitRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return crud.complete_lesson(db, current_user.id, lesson_id, req.score)

# ================= SARVAM SPEECH & ACCENT ANALYSIS ================= #

@app.post("/api/speech/analyze", response_model=schemas.SpeechAnalysisResponse)
async def analyze_voice(
    req: schemas.SpeechAnalysisRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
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
