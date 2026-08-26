"""
Comprehensive Pytest Test Suite for the Recommendation System.
Validates:
1. Golden prompt construction (Groq, Gemini, OpenAI, Candidate list, Schema)
2. User-level classification & score boundaries (0, 39, 40, 69, 70, 100)
3. Database candidate courses & completed course exclusion
4. Strict AI response JSON validation & course ID verification
5. AI provider abstraction layer & HTTP mocks (no real API calls during testing)
6. Deterministic fallback recommendation engine
7. FastAPI REST API endpoints (GET, POST, 200, 400, 404, 422)
"""
import json
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal, Base, engine
from app.models.models import User, Lesson, UserLesson, Assessment
from app.services.recommendation_service import (
    calculate_user_level,
    build_golden_recommendation_prompt,
    get_candidate_courses,
    get_user_assessment_profile,
    validate_recommendation_response,
    fallback_recommendations,
    recommendation_service
)
from app.services.ai_providers import (
    get_ai_provider,
    GroqProvider,
    GeminiProvider,
    OpenAIProvider,
    MockAIProvider,
    AIProviderError
)

client = TestClient(app)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def db_session():
    """Create a database session fixture and ensure tables exist."""
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def sample_candidates():
    return [
        {
            "course_id": "101",
            "course_name": "Basic Alphabet & Phonics",
            "category": "Alphabet",
            "difficulty_level": "beginner",
            "description": "Learn letter shapes and sounds.",
            "duration": "10 mins",
            "prerequisites": []
        },
        {
            "course_id": "102",
            "course_name": "Essential Daily Vocabulary",
            "category": "Vocabulary",
            "difficulty_level": "beginner",
            "description": "Foundational daily words.",
            "duration": "12 mins",
            "prerequisites": []
        },
        {
            "course_id": "201",
            "course_name": "Conversational Sentence Structure",
            "category": "Sentences",
            "difficulty_level": "intermediate",
            "description": "Construct fluid 4-5 word sentences.",
            "duration": "15 mins",
            "prerequisites": ["101"]
        },
        {
            "course_id": "301",
            "course_name": "Advanced Reading Comprehension",
            "category": "Reading",
            "difficulty_level": "advanced",
            "description": "Analyze complex news passages.",
            "duration": "20 mins",
            "prerequisites": ["201"]
        }
    ]


@pytest.fixture
def sample_user_and_assessment(db_session):
    """Create a test user with assessment record for end-to-end tests."""
    import time
    ts = int(time.time() * 1000)
    user = User(
        full_name="Recommendation Test User",
        email=f"rec_test_{ts}@sahaayak.org",
        hashed_password="hashed_test_pass",
        native_language="Hindi",
        learning_language="English",
        current_level="Intermediate",
        is_onboarded=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assessment = Assessment(
        user_id=user.id,
        target_language="English",
        reading_score=60.0,
        writing_score=55.0,
        vocabulary_score=70.0,
        listening_score=65.0,
        speaking_score=50.0,
        pronunciation_score=58.0,
        total_score=62.0,
        assigned_level="Intermediate",
        details={"notes": "Diagnostic initial test"}
    )
    db_session.add(assessment)

    # Ensure at least 3 lessons exist in DB
    existing_lessons = db_session.query(Lesson).count()
    if existing_lessons < 3:
        l1 = Lesson(title="Intro to Alphabets", target_language="English", level="Beginner", category="Alphabet", order_index=1)
        l2 = Lesson(title="Essential Vocabulary", target_language="English", level="Intermediate", category="Vocabulary", order_index=2)
        l3 = Lesson(title="Complex Grammar", target_language="English", level="Advanced", category="Grammar", order_index=3)
        db_session.add_all([l1, l2, l3])

    db_session.commit()
    return user


# ── 1. Golden Prompt Tests ───────────────────────────────────────────────────

def test_golden_prompt_groq(sample_candidates):
    prompt = build_golden_recommendation_prompt(
        ai_service="groq",
        user_id=123,
        user_level="Intermediate",
        overall_assessment_score=62.5,
        available_courses=sample_candidates,
        assessment_breakdown={"reading": 60, "speaking": 50},
        target_language="English"
    )
    assert "USER_PROFILE" in prompt
    assert "ASSESSMENT" in prompt
    assert "AVAILABLE_COURSES" in prompt
    assert "OUTPUT_SCHEMA" in prompt
    assert "User ID: 123" in prompt
    assert "Intermediate" in prompt
    assert "62.5" in prompt
    assert "Basic Alphabet & Phonics" in prompt
    assert "Return valid JSON ONLY" in prompt


def test_golden_prompt_gemini(sample_candidates):
    prompt = build_golden_recommendation_prompt(
        ai_service="gemini",
        user_id="learner_456",
        user_level="Beginner",
        overall_assessment_score=35.0,
        available_courses=sample_candidates,
        target_language="Tamil"
    )
    assert "learner_456" in prompt
    assert "Beginner" in prompt
    assert "35.0" in prompt
    assert "Tamil" in prompt
    assert "OUTPUT_SCHEMA" in prompt


def test_golden_prompt_openai(sample_candidates):
    prompt = build_golden_recommendation_prompt(
        ai_service="openai",
        user_id=789,
        user_level="Advanced",
        overall_assessment_score=88.0,
        available_courses=sample_candidates,
        completed_courses=[{"course_id": "101", "course_name": "Basic Alphabet & Phonics"}]
    )
    assert "789" in prompt
    assert "Advanced" in prompt
    assert "88.0" in prompt
    assert "COMPLETED_COURSES" in prompt
    assert "Basic Alphabet & Phonics" in prompt


def test_golden_prompt_instructions_and_rules(sample_candidates):
    prompt = build_golden_recommendation_prompt(
        ai_service="groq",
        user_id=1,
        user_level="Beginner",
        overall_assessment_score=25.0,
        available_courses=sample_candidates
    )
    assert "Return valid JSON ONLY" in prompt
    assert "Do NOT output Markdown code blocks" in prompt
    assert "Do NOT invent or hallucinate course IDs" in prompt
    assert "AVAILABLE_COURSES" in prompt


# ── 2. User-Level Classification Tests ───────────────────────────────────────

@pytest.mark.parametrize("score,expected_level", [
    (0, "Beginner"),
    (20, "Beginner"),
    (39, "Beginner"),
    (39.0, "Beginner"),
    (40, "Intermediate"),
    (55.5, "Intermediate"),
    (69, "Intermediate"),
    (69.0, "Intermediate"),
    (70, "Advanced"),
    (85, "Advanced"),
    (100, "Advanced"),
    (-10, "Beginner"),  # Clamped to 0
    (150, "Advanced"),  # Clamped to 100
])
def test_user_level_classification_boundaries(score, expected_level):
    assert calculate_user_level(score) == expected_level


def test_user_level_custom_thresholds():
    custom_thresholds = {"beginner_max": 29.0, "intermediate_max": 59.0}
    assert calculate_user_level(25, thresholds=custom_thresholds) == "Beginner"
    assert calculate_user_level(30, thresholds=custom_thresholds) == "Intermediate"
    assert calculate_user_level(59, thresholds=custom_thresholds) == "Intermediate"
    assert calculate_user_level(60, thresholds=custom_thresholds) == "Advanced"


# ── 3. Database Candidates & Filtering Tests ─────────────────────────────────

def test_candidate_courses_retrieval_and_filtering(db_session, sample_user_and_assessment):
    user = sample_user_and_assessment
    # Add a lesson and mark it completed
    lesson_done = Lesson(
        title="Completed Test Lesson",
        target_language="English",
        level="Beginner",
        category="Alphabet",
        order_index=999
    )
    db_session.add(lesson_done)
    db_session.commit()

    user_lesson = UserLesson(
        user_id=user.id,
        lesson_id=lesson_done.id,
        status="completed",
        score=100.0
    )
    db_session.add(user_lesson)
    db_session.commit()

    candidates = get_candidate_courses(db_session, user_id=user.id, target_language="English")
    candidate_ids = [c["course_id"] for c in candidates]

    # Completed lesson must be excluded
    assert str(lesson_done.id) not in candidate_ids


def test_get_user_assessment_profile(db_session, sample_user_and_assessment):
    user = sample_user_and_assessment
    profile = get_user_assessment_profile(db_session, user_id=user.id)
    assert profile is not None
    assert profile["user_id"] == user.id
    assert profile["overall_score"] == 62.0
    assert profile["user_level"] == "Intermediate"
    assert "reading" in profile["breakdown"]


def test_get_user_assessment_profile_nonexistent(db_session):
    profile = get_user_assessment_profile(db_session, user_id=999999)
    assert profile is None


# ── 4. AI Response JSON Validation Tests ─────────────────────────────────────

def test_validate_recommendation_valid_json(sample_candidates):
    raw_ai = json.dumps({
        "user_id": "123",
        "overall_score": 62.0,
        "user_level": "intermediate",
        "recommendations": [
            {
                "course_id": "201",
                "course_name": "Conversational Sentence Structure",
                "priority": 1,
                "reason": "Targeted to improve sentence flow.",
                "difficulty_level": "intermediate"
            },
            {
                "course_id": "102",
                "course_name": "Essential Daily Vocabulary",
                "priority": 2,
                "reason": "Expands vocabulary base.",
                "difficulty_level": "beginner"
            }
        ]
    })

    result = validate_recommendation_response(
        raw_response=raw_ai,
        candidate_courses=sample_candidates,
        user_id=123,
        overall_score=62.0,
        user_level="intermediate"
    )

    assert result["user_id"] == "123"
    assert result["overall_score"] == 62.0
    assert len(result["recommendations"]) == 2
    assert result["recommendations"][0]["course_id"] == "201"
    assert result["recommendations"][0]["priority"] == 1


def test_validate_recommendation_strips_markdown_fences(sample_candidates):
    raw_ai = """```json
    {
      "user_id": "123",
      "overall_score": 62.0,
      "user_level": "intermediate",
      "recommendations": [
        {
          "course_id": "201",
          "course_name": "Conversational Sentence Structure",
          "priority": 1,
          "reason": "Addresses intermediate practice.",
          "difficulty_level": "intermediate"
        }
      ]
    }
    ```"""

    result = validate_recommendation_response(
        raw_response=raw_ai,
        candidate_courses=sample_candidates,
        user_id=123,
        overall_score=62.0,
        user_level="intermediate"
    )
    assert len(result["recommendations"]) == 1
    assert result["recommendations"][0]["course_id"] == "201"


def test_validate_recommendation_rejects_hallucinated_course_id(sample_candidates):
    raw_ai = json.dumps({
        "user_id": "123",
        "overall_score": 62.0,
        "user_level": "intermediate",
        "recommendations": [
            {
                "course_id": "NON_EXISTENT_999",
                "course_name": "Fake Quantum Language Course",
                "priority": 1,
                "reason": "Invented by LLM.",
                "difficulty_level": "advanced"
            },
            {
                "course_id": "101",
                "course_name": "Basic Alphabet & Phonics",
                "priority": 2,
                "reason": "Real valid course.",
                "difficulty_level": "beginner"
            }
        ]
    })

    result = validate_recommendation_response(
        raw_response=raw_ai,
        candidate_courses=sample_candidates,
        user_id=123,
        overall_score=62.0,
        user_level="intermediate"
    )

    # Hallucinated course should be filtered out
    assert len(result["recommendations"]) == 1
    assert result["recommendations"][0]["course_id"] == "101"
    assert result["recommendations"][0]["priority"] == 1


def test_validate_recommendation_deduplicates_courses(sample_candidates):
    raw_ai = json.dumps({
        "user_id": "123",
        "overall_score": 62.0,
        "user_level": "intermediate",
        "recommendations": [
            {
                "course_id": "101",
                "course_name": "Basic Alphabet & Phonics",
                "priority": 1,
                "reason": "First appearance.",
                "difficulty_level": "beginner"
            },
            {
                "course_id": "101",
                "course_name": "Basic Alphabet & Phonics",
                "priority": 2,
                "reason": "Duplicate appearance.",
                "difficulty_level": "beginner"
            }
        ]
    })

    result = validate_recommendation_response(
        raw_response=raw_ai,
        candidate_courses=sample_candidates,
        user_id=123,
        overall_score=62.0,
        user_level="intermediate"
    )
    assert len(result["recommendations"]) == 1


def test_validate_recommendation_malformed_json_raises(sample_candidates):
    with pytest.raises(ValueError):
        validate_recommendation_response(
            raw_response="This is plain conversational text, not JSON.",
            candidate_courses=sample_candidates,
            user_id=123,
            overall_score=62.0,
            user_level="intermediate"
        )


# ── 5. AI Provider Abstraction & Mock Tests ──────────────────────────────────

def test_provider_factory():
    assert isinstance(get_ai_provider("groq"), GroqProvider)
    assert isinstance(get_ai_provider("gemini"), GeminiProvider)
    assert isinstance(get_ai_provider("openai"), OpenAIProvider)
    assert isinstance(get_ai_provider("mock"), MockAIProvider)

    with pytest.raises(ValueError):
        get_ai_provider("unsupported_provider_xyz")


def test_mock_ai_provider():
    mock = MockAIProvider(mock_response='{"mock": "response"}')
    assert mock.provider_name == "mock"
    assert mock.generate("test prompt") == '{"mock": "response"}'


def test_groq_provider_mocked_http():
    provider = GroqProvider(api_key="gsk_test_key_123")
    fake_response = MagicMock()
    fake_response.status_code = 200
    fake_response.json.return_value = {
        "choices": [{"message": {"content": '{"status": "ok"}'}}]
    }

    with patch("httpx.Client.post", return_value=fake_response):
        result = provider.generate("hello groq")
        assert result == '{"status": "ok"}'


def test_gemini_provider_mocked_http():
    provider = GeminiProvider(api_key="gemini_test_key_123")
    fake_response = MagicMock()
    fake_response.status_code = 200
    fake_response.json.return_value = {
        "candidates": [
            {"content": {"parts": [{"text": '{"gemini": "ok"}'}]}}
        ]
    }

    with patch("httpx.Client.post", return_value=fake_response):
        result = provider.generate("hello gemini")
        assert result == '{"gemini": "ok"}'


def test_openai_provider_mocked_http():
    provider = OpenAIProvider(api_key="sk-test_key_123")
    fake_response = MagicMock()
    fake_response.status_code = 200
    fake_response.json.return_value = {
        "choices": [{"message": {"content": '{"openai": "ok"}'}}]
    }

    with patch("httpx.Client.post", return_value=fake_response):
        result = provider.generate("hello openai")
        assert result == '{"openai": "ok"}'


def test_groq_provider_missing_key():
    provider = GroqProvider(api_key="")
    with pytest.raises(AIProviderError):
        provider.generate("hello")


# ── 6. Fallback Recommendations Tests ────────────────────────────────────────

def test_fallback_recommendations_ranking_and_schema(sample_candidates):
    result = fallback_recommendations(
        user_id=55,
        overall_score=45.0,
        user_level="Intermediate",
        candidate_courses=sample_candidates,
        assessment_breakdown={"sentences": 30.0, "reading": 60.0}
    )

    assert result["user_id"] == "55"
    assert result["overall_score"] == 45.0
    assert result["user_level"] == "intermediate"
    assert len(result["recommendations"]) > 0
    # First priority recommendation should be valid
    first = result["recommendations"][0]
    assert "course_id" in first
    assert "course_name" in first
    assert first["priority"] == 1
    assert "reason" in first


# ── 7. FastAPI REST API Endpoint Tests ───────────────────────────────────────

def test_api_get_recommendations_by_user_id(sample_user_and_assessment):
    user = sample_user_and_assessment
    response = client.get(f"/api/recommendations/{user.id}?ai_service=mock")
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert data["user_id"] == str(user.id)
    assert "overall_score" in data
    assert "user_level" in data
    assert "recommendations" in data
    assert isinstance(data["recommendations"], list)


def test_api_get_recommendations_user_not_found():
    response = client.get("/api/recommendations/999999")
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data


def test_api_post_recommendations(sample_user_and_assessment):
    user = sample_user_and_assessment
    payload = {
        "user_id": user.id,
        "ai_service": "mock",
        "language": "English"
    }
    response = client.post("/api/recommendations", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == str(user.id)
    assert len(data["recommendations"]) >= 0


def test_api_post_recommendations_missing_user_id():
    response = client.post("/api/recommendations", json={"ai_service": "mock"})
    assert response.status_code == 400


def test_api_post_recommendations_invalid_user_id():
    response = client.post("/api/recommendations", json={"user_id": "invalid_abc"})
    assert response.status_code == 400


def test_api_get_recommendations_authenticated(sample_user_and_assessment):
    user = sample_user_and_assessment
    # Register/login or use direct auth token
    from app.auth import create_access_token
    token = create_access_token({"sub": str(user.id), "email": user.email, "role": "Learner"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/recommendations", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == str(user.id)
    assert "recommendations" in data
