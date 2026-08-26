from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    native_language = Column(String, default="Hindi")
    learning_language = Column(String, default="English")
    role = Column(String, default="Learner") # Learner, Admin
    current_level = Column(String, default="Beginner") # Beginner, Intermediate, Advanced
    is_onboarded = Column(Boolean, default=False)
    xp = Column(Integer, default=0)
    streak_days = Column(Integer, default=0)
    profile_picture = Column(Text, nullable=True)
    profile_photo = Column(Text, nullable=True)
    two_factor_secret = Column(String, nullable=True)
    is_two_factor_enabled = Column(Boolean, default=False)
    last_active = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    user_lessons = relationship("UserLesson", back_populates="user", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="user", cascade="all, delete-orphan")
    learning_paths = relationship("LearningPath", back_populates="user", cascade="all, delete-orphan")
    quiz_attempts = relationship("QuizAttempt", back_populates="user", cascade="all, delete-orphan")
    voice_recordings = relationship("VoiceRecording", back_populates="user", cascade="all, delete-orphan")
    progress_reports = relationship("ProgressReport", back_populates="user", cascade="all, delete-orphan")
    achievements = relationship("UserAchievement", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    lesson_attempts = relationship("LessonAttempt", back_populates="user", cascade="all, delete-orphan")
    ai_conversations = relationship("AIConversation", back_populates="user", cascade="all, delete-orphan")
    learning_plans = relationship("LearningPlan", back_populates="user", cascade="all, delete-orphan")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")

class Admin(Base):

    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    permissions = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    target_language = Column(String, index=True, nullable=False) # English, Hindi, etc.
    native_language = Column(String, index=True, default="Hindi")
    level = Column(String, default="Beginner") # Beginner, Intermediate, Advanced
    category = Column(String, default="Alphabet") # Alphabet, Words, Sentences, Reading, Conversation, Grammar, Vocabulary
    order_index = Column(Integer, default=1)
    reading_material = Column(Text, nullable=True)
    examples = Column(JSON, default=list) # [{text, translation, audio_url}]
    vocabulary_cards = Column(JSON, default=list) # [{word, translation, meaning, example}]
    xp_reward = Column(Integer, default=20)
    estimated_minutes = Column(Integer, default=10)
    created_at = Column(DateTime, default=datetime.utcnow)

    quizzes = relationship("Quiz", back_populates="lesson", cascade="all, delete-orphan")
    user_lessons = relationship("UserLesson", back_populates="lesson", cascade="all, delete-orphan")
    lesson_attempts = relationship("LessonAttempt", back_populates="lesson", cascade="all, delete-orphan")

class UserLesson(Base):
    __tablename__ = "user_lessons"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    status = Column(String, default="in_progress") # in_progress, completed
    score = Column(Float, default=0.0)
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="user_lessons")
    lesson = relationship("Lesson", back_populates="user_lessons")

class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_language = Column(String, nullable=False)
    reading_score = Column(Float, default=0.0)
    writing_score = Column(Float, default=0.0)
    vocabulary_score = Column(Float, default=0.0)
    listening_score = Column(Float, default=0.0)
    speaking_score = Column(Float, default=0.0)
    pronunciation_score = Column(Float, default=0.0)
    total_score = Column(Float, default=0.0)
    assigned_level = Column(String, default="Beginner") # Beginner (0-40), Intermediate (41-75), Advanced (76-100)
    details = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="assessments")

class LearningPath(Base):
    __tablename__ = "learning_paths"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_language = Column(String, nullable=False)
    assigned_level = Column(String, default="Beginner")
    modules = Column(JSON, default=list) # [{title, category, lessons: []}]
    current_module_index = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="learning_paths")

class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=True)
    quiz_type = Column(String, default="mcq") # mcq, fill_in_blanks, sentence_correction, reading_comprehension
    question = Column(Text, nullable=False)
    options = Column(JSON, default=list) # ["Option A", "Option B", ...]
    correct_answer = Column(String, nullable=False)
    explanation = Column(Text, nullable=True)
    difficulty = Column(String, default="Easy") # Easy, Medium, Hard
    points = Column(Integer, default=10)

    lesson = relationship("Lesson", back_populates="quizzes")
    attempts = relationship("QuizAttempt", back_populates="quiz", cascade="all, delete-orphan")

class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False)
    user_answer = Column(String, nullable=False)
    is_correct = Column(Boolean, default=False)
    score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="quiz_attempts")
    quiz = relationship("Quiz", back_populates="attempts")

class VoiceRecording(Base):
    __tablename__ = "voice_recordings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=True)
    target_text = Column(Text, nullable=False)
    transcribed_text = Column(Text, nullable=True)
    pronunciation_score = Column(Float, default=0.0)
    accuracy_score = Column(Float, default=0.0)
    fluency_score = Column(Float, default=0.0)
    overall_score = Column(Float, default=0.0)
    feedback = Column(Text, nullable=True)
    audio_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="voice_recordings")

class ProgressReport(Base):
    __tablename__ = "progress_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lessons_completed = Column(Integer, default=0)
    quizzes_taken = Column(Integer, default=0)
    avg_quiz_score = Column(Float, default=0.0)
    avg_speaking_score = Column(Float, default=0.0)
    reading_proficiency = Column(Float, default=0.0)
    writing_proficiency = Column(Float, default=0.0)
    listening_proficiency = Column(Float, default=0.0)
    speaking_proficiency = Column(Float, default=0.0)
    xp_earned = Column(Integer, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="progress_reports")

class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    icon = Column(String, default="🌟")
    criteria_type = Column(String, default="manual") # manual, xp_threshold, lessons_count, streak_count, score_threshold
    criteria_value = Column(Integer, default=0)
    xp_reward = Column(Integer, default=50)

    user_achievements = relationship("UserAchievement", back_populates="achievement", cascade="all, delete-orphan")

class UserAchievement(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    achievement_id = Column(Integer, ForeignKey("achievements.id"), nullable=False)
    unlocked_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement", back_populates="user_achievements")

# --- NEW TABLES ---

class LessonAttempt(Base):
    """Tracks each attempt a user makes at a lesson quiz/activity."""
    __tablename__ = "lesson_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    score = Column(Float, default=0.0)
    max_score = Column(Float, default=0.0)
    percentage = Column(Float, default=0.0)
    correct_count = Column(Integer, default=0)
    wrong_count = Column(Integer, default=0)
    time_taken_seconds = Column(Integer, default=0)
    xp_earned = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="lesson_attempts")
    lesson = relationship("Lesson", back_populates="lesson_attempts")
    answers = relationship("LessonAnswer", back_populates="attempt", cascade="all, delete-orphan")

class LessonAnswer(Base):
    """Individual answer record within a lesson attempt."""
    __tablename__ = "lesson_answers"

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey("lesson_attempts.id"), nullable=False)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=True)
    question_text = Column(Text, nullable=True)
    user_answer = Column(String, nullable=False)
    correct_answer = Column(String, nullable=False)
    is_correct = Column(Boolean, default=False)
    points_earned = Column(Integer, default=0)

    attempt = relationship("LessonAttempt", back_populates="answers")

class Notification(Base):
    """Database-driven notification for users."""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(String, default="info") # lesson_completed, achievement, streak, xp_milestone, info
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    icon = Column(String, default="📢")
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")

class OfficialLearning(Base):
    """Curated learning resources and articles."""
    __tablename__ = "official_learning"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=True)
    category = Column(String, default="Reading") # Reading, Writing, Grammar, Vocabulary, Speaking
    difficulty = Column(String, default="Beginner")
    duration_minutes = Column(Integer, default=5)
    language = Column(String, default="English")
    icon = Column(String, default="📖")
    created_at = Column(DateTime, default=datetime.utcnow)

class LearningPlan(Base):
    """User-specific learning plan with target goals."""
    __tablename__ = "learning_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, default="My Learning Plan")
    target_date = Column(DateTime, nullable=True)
    daily_goal_minutes = Column(Integer, default=15)
    status = Column(String, default="active") # active, completed, paused
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="learning_plans")
    items = relationship("LearningPlanItem", back_populates="plan", cascade="all, delete-orphan")

class LearningPlanItem(Base):
    """Individual item within a learning plan."""
    __tablename__ = "learning_plan_items"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("learning_plans.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=True)
    title = Column(String, nullable=False)
    category = Column(String, default="General")
    status = Column(String, default="pending") # pending, in_progress, completed
    order_index = Column(Integer, default=1)

    plan = relationship("LearningPlan", back_populates="items")

class AIConversation(Base):
    """Persisted AI Tutor conversation threads."""
    __tablename__ = "ai_conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, default="New Conversation")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="ai_conversations")
    messages = relationship("AIMessage", back_populates="conversation", cascade="all, delete-orphan")

class AIMessage(Base):
    """Individual message in an AI conversation thread."""
    __tablename__ = "ai_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("ai_conversations.id"), nullable=False)
    role = Column(String, nullable=False) # user, assistant
    content = Column(Text, nullable=False)
    source = Column(String, nullable=True) # "RAG", "OpenAI", "Fallback"
    suggestions = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("AIConversation", back_populates="messages")
 
class RefreshToken(Base):
    """Persisted refresh tokens with cryptographic hash and revocation status."""
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token_hash = Column(String, unique=True, index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="refresh_tokens")


class RevokedToken(Base):
    """Denylist / Blocklist of revoked JWT tokens and JTIs (e.g. after explicit logout)."""
    __tablename__ = "revoked_tokens"

    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String, unique=True, index=True, nullable=False)
    token_hash = Column(String, unique=True, index=True, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    revoked_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)


