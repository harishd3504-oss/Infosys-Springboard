from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

# Auth Schemas
class UserRegister(BaseModel):
    email: str
    username: str
    password: str
    full_name: Optional[str] = "Learner"
    selected_language: Optional[str] = "Hindi"

class UserLogin(BaseModel):
    username_or_email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    username: str
    email: str

# Profile Schemas
class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    selected_language: Optional[str] = None
    avatar_emoji: Optional[str] = None

class ProfileResponse(BaseModel):
    user_id: int
    username: str
    email: str
    full_name: str
    selected_language: str
    level_tier: str
    xp: int
    streak_days: int
    avatar_emoji: str

    class Config:
        from_attributes = True

# Initial Assessment
class AssessmentQuestion(BaseModel):
    id: int
    language: str
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    category: str

    class Config:
        from_attributes = True

class AssessmentSubmission(BaseModel):
    language: str
    answers: dict  # {question_id: selected_option}

class AssessmentResult(BaseModel):
    score_percentage: float
    recommended_level: str  # Beginner, Intermediate, Advanced
    correct_count: int
    total_count: int
    message: str

# Lessons & Quizzes
class QuizResponse(BaseModel):
    id: int
    quiz_type: str
    prompt: str
    option_a: Optional[str]
    option_b: Optional[str]
    option_c: Optional[str]
    option_d: Optional[str]
    audio_script: Optional[str]

    class Config:
        from_attributes = True

class QuizSubmit(BaseModel):
    quiz_id: int
    selected_answer: str

class LessonResponse(BaseModel):
    id: int
    language: str
    title: str
    category: str
    order_index: int
    description: str
    difficulty: str
    estimated_minutes: int
    is_completed: bool = False
    quizzes: List[QuizResponse] = []

    class Config:
        from_attributes = True

class LessonSubmitRequest(BaseModel):
    score: float

# Speech Analysis Schemas
class SpeechAnalysisRequest(BaseModel):
    target_text: str
    language: str
    audio_base64: Optional[str] = None # Simulated or real recorded base64 string

class SpeechAnalysisResponse(BaseModel):
    target_text: str
    recognized_text: str
    pronunciation_score: float
    accent_score: float
    fluency_score: float
    overall_score: float
    phoneme_breakdown: List[dict]
    pitch_harmony: float
    sarvam_ai_feedback: str

# AI Tutor Schemas
class TutorChatRequest(BaseModel):
    message: str
    language: str
    user_level: Optional[str] = "Beginner"

class TutorChatResponse(BaseModel):
    reply: str
    translated_text: str
    grammar_tip: Optional[str]
    suggested_replies: List[str]

# Gamification Schemas
class LeaderboardEntry(BaseModel):
    rank: int
    username: str
    avatar_emoji: str
    selected_language: str
    level_tier: str
    xp: int

class AchievementResponse(BaseModel):
    id: int
    code: str
    name: str
    description: str
    icon: str
    xp_reward: int
    unlocked: bool = False
