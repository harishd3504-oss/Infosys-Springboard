"""
Pytest configuration and shared fixtures for Sahaayak test suite.
"""
import os
import sys
import base64
import struct
import math
import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Ensure backend directory is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.main import app
from app.database import Base, get_db
from app.models.models import User, Lesson, ProgressReport, Achievement
from app.auth import get_password_hash, create_access_token

# Use in-memory SQLite database with StaticPool for thread-safe test isolation
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def generate_synthetic_wav_base64(duration_seconds: float = 1.5, sample_rate: int = 16000, frequency: float = 440.0, amplitude: float = 16000.0) -> str:
    """Generate a valid WAV audio file with a sinusoidal tone as base64 string."""
    num_samples = int(duration_seconds * sample_rate)
    raw_pcm = bytearray()
    for i in range(num_samples):
        t = float(i) / sample_rate
        sample = int(amplitude * math.sin(2.0 * math.pi * frequency * t))
        sample = max(-32768, min(32767, sample))
        raw_pcm.extend(struct.pack("<h", sample))

    byte_rate = sample_rate * 2
    block_align = 2
    data_size = len(raw_pcm)
    chunk_size = 36 + data_size

    header = bytearray()
    header.extend(b'RIFF')
    header.extend(struct.pack('<I', chunk_size))
    header.extend(b'WAVEfmt ')
    header.extend(struct.pack('<I', 16))
    header.extend(struct.pack('<H', 1))
    header.extend(struct.pack('<H', 1))
    header.extend(struct.pack('<I', sample_rate))
    header.extend(struct.pack('<I', byte_rate))
    header.extend(struct.pack('<H', block_align))
    header.extend(struct.pack('<H', 16))
    header.extend(b'data')
    header.extend(struct.pack('<I', data_size))

    wav_bytes = bytes(header + raw_pcm)
    return base64.b64encode(wav_bytes).decode('utf-8')


def generate_silent_wav_base64(duration_seconds: float = 1.0, sample_rate: int = 16000) -> str:
    """Generate a silent WAV file with 0 amplitude as base64 string."""
    return generate_synthetic_wav_base64(duration_seconds=duration_seconds, sample_rate=sample_rate, frequency=0.0, amplitude=0.0)


@pytest.fixture(scope="session", autouse=True)
def init_test_database():
    """Create all database tables once for the test session."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session() -> Generator:
    """Provide a transactional database session for each test, rolling back upon completion."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    # Seed baseline achievements if none exist
    if session.query(Achievement).count() == 0:
        a1 = Achievement(id=1, code="first_words", name="First Words", description="Complete your first lesson", icon="🎯", criteria_type="lessons_count", criteria_value=1, xp_reward=50)
        session.add(a1)
        session.commit()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db_session) -> Generator:
    """FastAPI TestClient with overridden database session dependency."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_user(db_session) -> User:
    """Create a standard verified test learner user."""
    user = User(
        full_name="Harish Learner",
        email="testlearner@sahaayak.org",
        hashed_password=get_password_hash("ValidSecurePassword123!"),
        native_language="Hindi",
        learning_language="English",
        role="Learner",
        current_level="Beginner",
        is_onboarded=True,
        xp=100,
        streak_days=3
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    progress = ProgressReport(user_id=user.id, speaking_proficiency=75.0, avg_speaking_score=75.0)
    db_session.add(progress)
    db_session.commit()

    return user


@pytest.fixture(scope="function")
def test_admin(db_session) -> User:
    """Create an administrator test user."""
    admin = User(
        full_name="System Admin",
        email="admin@sahaayak.org",
        hashed_password=get_password_hash("AdminMasterKey2026!"),
        native_language="English",
        learning_language="English",
        role="Admin",
        current_level="Advanced",
        is_onboarded=True,
        xp=1000,
        streak_days=30
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


@pytest.fixture(scope="function")
def auth_headers(test_user) -> dict:
    """Provide valid JWT bearer authentication headers for test learner."""
    token = create_access_token({"sub": str(test_user.id), "email": test_user.email, "role": test_user.role})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="function")
def admin_auth_headers(test_admin) -> dict:
    """Provide valid JWT bearer authentication headers for test administrator."""
    token = create_access_token({"sub": str(test_admin.id), "email": test_admin.email, "role": test_admin.role})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="function")
def sample_lesson(db_session) -> Lesson:
    """Create a sample curriculum lesson for testing."""
    lesson = Lesson(
        title="Greetings & Daily Phrases",
        description="Learn fundamental spoken greetings in English and Indic languages.",
        target_language="English",
        native_language="Hindi",
        level="Beginner",
        category="Conversation",
        order_index=1,
        reading_material="Namaste means hello and respect. Sahaayak is your learning partner.",
        examples=[{"text": "Hello, how are you?", "translation": "नमस्ते, आप कैसे हैं?"}],
        vocabulary_cards=[{"word": "Namaste", "translation": "नमस्ते", "meaning": "Greeting", "example": "Namaste friend"}],
        xp_reward=25,
        estimated_minutes=10
    )
    db_session.add(lesson)
    db_session.commit()
    db_session.refresh(lesson)
    return lesson


@pytest.fixture(scope="session")
def valid_audio_base64() -> str:
    """Session fixture providing a valid PCM WAV base64 audio payload."""
    return generate_synthetic_wav_base64(duration_seconds=2.0, frequency=300.0)


@pytest.fixture(scope="session")
def silence_audio_base64() -> str:
    """Session fixture providing a pure silence WAV base64 audio payload."""
    return generate_silent_wav_base64(duration_seconds=1.5)
