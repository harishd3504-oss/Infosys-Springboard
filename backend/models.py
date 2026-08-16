from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    profile = relationship("UserProfile", back_populates="user", uselist=False)
    progress_records = relationship("UserProgress", back_populates="user")
    speaking_records = relationship("SpeakingRecord", back_populates="user")
    achievements = relationship("UserAchievement", back_populates="user")

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    full_name = Column(String, default="Learner")
    selected_language = Column(String, default="Hindi")
    level_tier = Column(String, default="Beginner")  # Beginner, Intermediate, Advanced
    xp = Column(Integer, default=0)
    streak_days = Column(Integer, default=1)
    last_active_date = Column(String, default=lambda: datetime.utcnow().strftime("%Y-%m-%d"))
    avatar_emoji = Column(String, default="🚀")

    user = relationship("User", back_populates="profile")

class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    language = Column(String, index=True, nullable=False) # e.g. Hindi, Tamil, Telugu
    title = Column(String, nullable=False)
    category = Column(String, default="Basics") # Basics, Greetings, Vocabulary, Grammar, Conversation, Voice
    order_index = Column(Integer, default=1)
    description = Column(Text, nullable=True)
    difficulty = Column(String, default="Easy") # Easy, Medium, Hard
    estimated_minutes = Column(Integer, default=5)

    quizzes = relationship("Quiz", back_populates="lesson")

class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    quiz_type = Column(String, default="multiple_choice") # multiple_choice, fill_blank, match_pair, voice_repeat
    prompt = Column(Text, nullable=False)
    option_a = Column(String, nullable=True)
    option_b = Column(String, nullable=True)
    option_c = Column(String, nullable=True)
    option_d = Column(String, nullable=True)
    correct_answer = Column(String, nullable=False)
    audio_script = Column(String, nullable=True)
    explanation = Column(Text, nullable=True)

    lesson = relationship("Lesson", back_populates="quizzes")

class InitialAssessment(Base):
    __tablename__ = "initial_assessments"

    id = Column(Integer, primary_key=True, index=True)
    language = Column(String, index=True, nullable=False)
    question = Column(Text, nullable=False)
    option_a = Column(String, nullable=False)
    option_b = Column(String, nullable=False)
    option_c = Column(String, nullable=False)
    option_d = Column(String, nullable=False)
    correct_answer = Column(String, nullable=False)
    category = Column(String, default="General")

class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    status = Column(String, default="completed") # in_progress, completed
    score = Column(Float, default=100.0)
    completed_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="progress_records")

class SpeakingRecord(Base):
    __tablename__ = "speaking_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    language = Column(String, default="Hindi")
    target_text = Column(Text, nullable=False)
    recognized_text = Column(Text, nullable=True)
    pronunciation_score = Column(Float, default=0.0)
    accent_score = Column(Float, default=0.0)
    fluency_score = Column(Float, default=0.0)
    overall_score = Column(Float, default=0.0)
    feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="speaking_records")

class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    icon = Column(String, default="🏆")
    xp_reward = Column(Integer, default=50)

    user_achievements = relationship("UserAchievement", back_populates="achievement")

class UserAchievement(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    achievement_id = Column(Integer, ForeignKey("achievements.id"), nullable=False)
    unlocked_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement", back_populates="user_achievements")

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token_hash = Column(String, unique=True, index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")

class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String, unique=True, index=True, nullable=False)
    token_hash = Column(String, unique=True, index=True, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    revoked_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)

