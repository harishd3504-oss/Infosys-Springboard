from pydantic import BaseModel, EmailStr, Field, model_validator
from typing import Optional, List, Dict, Any, Union
from datetime import datetime

# --- Auth Schemas ---
class UserRegister(BaseModel):
    full_name: Optional[str] = None
    fullName: Optional[str] = None
    email: EmailStr
    password: str = Field(..., min_length=6)
    native_language: Optional[str] = "Hindi"
    learning_language: Optional[str] = "English"
    preferredLanguage: Optional[str] = None
    nativeLanguage: Optional[str] = None
    targetLanguage: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def normalize_fields(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "fullName" in data and not data.get("full_name"):
                data["full_name"] = data["fullName"]
            if "targetLanguage" in data and not data.get("learning_language"):
                data["learning_language"] = data["targetLanguage"]
            if "preferredLanguage" in data:
                if not data.get("learning_language"):
                    data["learning_language"] = data["preferredLanguage"]
                if not data.get("native_language"):
                    data["native_language"] = data["preferredLanguage"]
            if "nativeLanguage" in data and not data.get("native_language"):
                data["native_language"] = data["nativeLanguage"]
        return data

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token: Optional[str] = None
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
    profile_picture: Optional[str] = None
    profile_photo: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
        from_attributes = True

class UserUpdateLanguage(BaseModel):
    learning_language: Optional[str] = None
    language: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def normalize_lang(cls, data: Any) -> Any:
        if isinstance(data, dict):
            if "language" in data and not data.get("learning_language"):
                data["learning_language"] = data["language"]
        return data

# --- Assessment Schemas ---
class AssessmentSubmit(BaseModel):
    target_language: str = "English"
    level: Optional[str] = "Beginner"
    selected_level: Optional[str] = "Beginner"
    reading_answers: Dict[str, Any] = {}
    writing_response: Union[str, Dict[str, Any]] = ""
    vocabulary_answers: Dict[str, Any] = {}
    listening_answers: Dict[str, Any] = {}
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
    today_study_targets: Optional[List[Dict[str, Any]]] = []
    recommended_study_schedule: Optional[List[Dict[str, Any]]] = []
    progress_summary: Optional[Dict[str, Any]] = None
    next_recommended_lesson: Optional[Dict[str, Any]] = None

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
    is_completed: bool = False
    status: str = "not_started"

    class Config:
        from_attributes = True

class LessonDetailOut(LessonOut):
    reading_material: Optional[str]
    examples: List[Any] = []
    vocabulary_cards: List[Any] = []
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
    audio_base64: Optional[str] = None
    transcription: Optional[str] = None
    attempt_id: Optional[str] = None
    duration_seconds: Optional[float] = None
    language: Optional[str] = None

class VoiceAuthenticitySchema(BaseModel):
    classification: str = "unknown"  # human, likely_human, likely_synthetic, synthetic, unknown
    human_probability: float = 0.0
    synthetic_probability: float = 0.0
    confidence: float = 0.0
    spectral_flatness: Optional[float] = None
    pitch_variability: Optional[float] = None

class SpeechDetectionSchema(BaseModel):
    speech_detected: bool = False
    speech_duration_seconds: float = 0.0
    audio_quality: float = 0.0
    vad_status: str = "SILENCE"  # SPEECH, SILENCE, BACKGROUND_NOISE, MIXED

class TranscriptionSchema(BaseModel):
    text: str = ""
    confidence: float = 0.0

class ContentAccuracySchema(BaseModel):
    score: float = 0.0
    word_accuracy: float = 0.0
    missing_words: List[str] = []
    extra_words: List[str] = []
    incorrect_words: List[str] = []

class SpeechScoreSchema(BaseModel):
    overall: float = 0.0
    word_accuracy: float = 0.0
    pronunciation_accuracy: float = 0.0
    fluency: float = 0.0

class VoiceAnalysisDetails(BaseModel):
    voice_authenticity: VoiceAuthenticitySchema
    speech_detection: SpeechDetectionSchema
    transcription: TranscriptionSchema
    content_accuracy: ContentAccuracySchema
    speech_score: SpeechScoreSchema
    final_score: float = 0.0

class VoiceAnalysisResponse(BaseModel):
    status: str  # success, invalid, rejected, needs_retry
    reason: str  # HUMAN_SPEECH_VALIDATED, NO_SPEECH_DETECTED, AUDIO_TOO_SHORT, AUDIO_QUALITY_TOO_LOW, SYNTHETIC_VOICE_DETECTED, VOICE_AUTHENTICITY_UNCERTAIN
    message: Optional[str] = None
    attempt_id: Optional[str] = None
    analysis: Optional[VoiceAnalysisDetails] = None

class VoiceRecordingOut(BaseModel):
    id: int
    target_text: str
    transcribed_text: Optional[str] = None
    pronunciation_score: float = 0.0
    accuracy_score: float = 0.0
    fluency_score: float = 0.0
    overall_score: float = 0.0
    feedback: Optional[str] = None
    status: Optional[str] = "success"
    reason: Optional[str] = "HUMAN_SPEECH_VALIDATED"
    attempt_id: Optional[str] = None
    analysis: Optional[Dict[str, Any]] = None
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
    continue_lesson: Optional[Dict[str, Any]] = None
    recommended_lesson: Optional[Dict[str, Any]] = None
    xp: int
    streak_days: int
    recent_activity: List[Dict[str, Any]] = []
    badges: List[Dict[str, Any]] = []
    all_completed: bool = False
    completed_lessons_count: int = 0
    total_lessons_count: int = 0

# --- AI Service Schemas ---
class TutorQuery(BaseModel):
    query: Optional[str] = None
    message: Optional[str] = None
    context_lesson_id: Optional[int] = None
    lesson_id: Optional[int] = None
    language: str = "English"
    native_language: str = "Hindi"

class TutorResponse(BaseModel):
    answer: str
    suggestions: List[str] = []
    source: Optional[str] = "AI Tutor"

class CourseRecommendationItem(BaseModel):
    course_id: Union[str, int]
    course_name: str
    priority: int
    reason: str
    difficulty_level: str

class RecommendationResponse(BaseModel):
    user_id: Union[str, int]
    overall_score: float
    user_level: str
    recommendations: List[CourseRecommendationItem] = []
    # Backward compatibility fields for legacy frontend
    recommended_lessons: Optional[List[Dict[str, Any]]] = None
    focus_areas: Optional[List[str]] = None
    adaptive_notes: Optional[str] = None
    proficiency: Optional[str] = None
    difficulty_target: Optional[str] = None

class RecommendationRequest(BaseModel):
    user_id: Optional[Union[str, int]] = None
    ai_service: Optional[str] = None
    language: Optional[str] = None
    thresholds: Optional[Dict[str, Any]] = None

class RecommendationOut(BaseModel):
    user_id: Optional[Union[str, int]] = None
    overall_score: Optional[float] = None
    user_level: Optional[str] = None
    recommendations: Optional[List[CourseRecommendationItem]] = []
    recommended_lessons: Optional[List[Dict[str, Any]]] = []
    focus_areas: Optional[List[str]] = []
    adaptive_notes: Optional[str] = ""

# --- Lesson Attempt Schemas ---
class LessonAttemptAnswer(BaseModel):
    quiz_id: Optional[int] = None
    question_text: Optional[str] = None
    user_answer: str = ""
    correct_answer: Optional[str] = ""

class LessonAttemptSubmit(BaseModel):
    answers: List[LessonAttemptAnswer]
    time_taken_seconds: int = 0

class LessonAttemptOut(BaseModel):
    id: int
    lesson_id: int
    score: float
    max_score: float
    percentage: float
    correct_count: int
    wrong_count: int
    xp_earned: int
    results: List[Dict[str, Any]] = []

# --- Notification Schemas ---
class NotificationOut(BaseModel):
    id: int
    type: str
    title: str
    message: str
    icon: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True

# --- AI Chat Schemas ---
class AIChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None
    lesson_id: Optional[int] = None

class AIChatResponse(BaseModel):
    answer: str
    conversation_id: int
    suggestions: List[str] = []
    source: str = "AI Tutor"

class AIConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

class AIMessageOut(BaseModel):
    id: int
    role: str
    content: str
    source: Optional[str]
    suggestions: List[str] = []
    created_at: datetime

# --- Learning Plan Schemas ---
class LearningPlanItemCreate(BaseModel):
    title: str
    category: str = "General"
    lesson_id: Optional[int] = None

class LearningPlanItemUpdate(BaseModel):
    status: str

class LearningPlanOut(BaseModel):
    id: int
    title: str
    daily_goal_minutes: int
    status: str
    items: List[Dict[str, Any]] = []

# --- Official Learning Schemas ---
class OfficialLearningOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    content: Optional[str]
    category: str
    difficulty: str
    duration_minutes: int
    language: str
    icon: str

    class Config:
        from_attributes = True

# --- Mark Onboarded Schema ---
class MarkOnboarded(BaseModel):
    level: str = "Beginner"

class TutorWidgetQuery(BaseModel):
    message: str
    lesson_id: Optional[int] = None
