from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- Auth Schemas ---
class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)
    native_language: str = "Hindi"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]

class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    native_language: str
    learning_language: str
    role: str
    current_level: str
    is_onboarded: bool
    xp: int
    streak_days: int
    created_at: datetime

    class Config:
        from_attributes = True

class UserUpdateLanguage(BaseModel):
    learning_language: str

# --- Assessment Schemas ---
class AssessmentSubmit(BaseModel):
    target_language: str
    reading_answers: Dict[str, str] = {}
    writing_response: str = ""
    vocabulary_answers: Dict[str, str] = {}
    listening_answers: Dict[str, str] = {}
    speaking_transcript: Optional[str] = None
    pronunciation_score_input: Optional[float] = None

class AssessmentOut(BaseModel):
    id: int
    user_id: int
    target_language: str
    reading_score: float
    writing_score: float
    vocabulary_score: float
    listening_score: float
    speaking_score: float
    pronunciation_score: float
    total_score: float
    assigned_level: str
    details: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True

# --- Learning Path Schemas ---
class ModuleInfo(BaseModel):
    title: str
    category: str
    lessons: List[Dict[str, Any]]

class LearningPathOut(BaseModel):
    id: int
    user_id: int
    target_language: str
    assigned_level: str
    modules: List[Any]
    current_module_index: int

    class Config:
        from_attributes = True

# --- Lesson Schemas ---
class LessonCreate(BaseModel):
    title: str
    description: Optional[str] = None
    target_language: str
    native_language: str = "Hindi"
    level: str = "Beginner"
    category: str = "Alphabet"
    order_index: int = 1
    reading_material: Optional[str] = None
    examples: List[Dict[str, Any]] = []
    vocabulary_cards: List[Dict[str, Any]] = []
    xp_reward: int = 20

class LessonOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    target_language: str
    native_language: str
    level: str
    category: str
    order_index: int
    xp_reward: int

    class Config:
        from_attributes = True

class LessonDetailOut(LessonOut):
    reading_material: Optional[str]
    examples: List[Any]
    vocabulary_cards: List[Any]
    quizzes: List[Any] = []

# --- Quiz Schemas ---
class QuizOut(BaseModel):
    id: int
    lesson_id: Optional[int]
    quiz_type: str
    question: str
    options: List[str]
    explanation: Optional[str]

    class Config:
        from_attributes = True

class QuizSubmit(BaseModel):
    quiz_id: int
    user_answer: str

class QuizAttemptOut(BaseModel):
    id: int
    quiz_id: int
    user_answer: str
    is_correct: bool
    score: float

    class Config:
        from_attributes = True

# --- Voice Practice Schemas ---
class VoiceSubmit(BaseModel):
    lesson_id: Optional[int] = None
    target_text: str
    audio_base64: Optional[str] = None # Base64 encoded audio string
    transcription: Optional[str] = None # Recognized live speech text

class VoiceRecordingOut(BaseModel):
    id: int
    target_text: str
    transcribed_text: Optional[str]
    pronunciation_score: float
    accuracy_score: float
    fluency_score: float
    overall_score: float
    feedback: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# --- Progress & Dashboard Schemas ---
class ProgressReportOut(BaseModel):
    lessons_completed: int
    quizzes_taken: int
    avg_quiz_score: float
    avg_speaking_score: float
    reading_proficiency: float
    writing_proficiency: float
    listening_proficiency: float
    speaking_proficiency: float
    xp_earned: int

    class Config:
        from_attributes = True

class DashboardDataOut(BaseModel):
    user: UserOut
    current_level: str
    learning_language: str
    continue_lesson: Optional[Dict[str, Any]]
    recommended_lesson: Optional[Dict[str, Any]]
    xp: int
    streak_days: int
    recent_activity: List[Dict[str, Any]]
    badges: List[Dict[str, Any]]

# --- AI Service Schemas ---
class TutorQuery(BaseModel):
    query: str
    context_lesson_id: Optional[int] = None
    language: str = "English"
    native_language: str = "Hindi"

class TutorResponse(BaseModel):
    answer: str
    suggestions: List[str] = []
    source: str = "AI Tutor"

class RecommendationOut(BaseModel):
    recommended_lessons: List[Dict[str, Any]]
    focus_areas: List[str]
    adaptive_notes: str
