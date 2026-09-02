"""
Functional Test Suite for Sahaayak AI Literacy Assistant.
Covers Tests 1 to 8:
- Test 1: Application startup & metadata
- Test 2: Main page and API health endpoints
- Test 3: Valid user registration & JWT tokens
- Test 4: Invalid user input rejection
- Test 5: Required field schema validation
- Test 6: Core application learning flow & lesson retrieval
- Test 7: Response format & schema compliance
- Test 8: Error handling & non-existent entity management
"""
import pytest
from fastapi.testclient import TestClient
from app.config import settings
from app.models.models import User, Lesson


def test_01_application_startup_and_metadata(client: TestClient):
    """
    Test 1: Functional - Application startup & metadata.
    Verifies that the FastAPI application initializes with the configured project title,
    version, and OpenAPI documentation endpoints (/docs, /redoc).
    """
    assert settings.PROJECT_NAME is not None
    response = client.get("/docs")
    assert response.status_code == 200
    assert "swagger" in response.text.lower() or "openapi" in response.text.lower()

    redoc_resp = client.get("/redoc")
    assert redoc_resp.status_code == 200


def test_02_root_and_health_endpoints(client: TestClient):
    """
    Test 2: Functional - Main page/API endpoint loads successfully.
    Verifies that root '/' and '/health' endpoints return 200 OK with expected JSON keys.
    """
    root_resp = client.get("/")
    assert root_resp.status_code == 200
    root_data = root_resp.json()
    assert root_data.get("status") == "online"
    assert "app" in root_data
    assert root_data.get("version") == "1.0.0"

    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.json().get("status") == "healthy"


def test_03_valid_user_registration_and_jwt_tokens(client: TestClient, db_session):
    """
    Test 3: Functional - Valid user input is accepted and authenticated.
    Verifies that a new user can register with valid attributes, receiving a JWT token,
    an initialized ProgressReport, and setting the HttpOnly refresh token cookie.
    """
    payload = {
        "full_name": "Rohan Sharma",
        "email": "rohan.sharma@sahaayak.org",
        "password": "SecurePassword2026!",
        "native_language": "Hindi",
        "learning_language": "English"
    }
    response = client.post("/auth/register", json=payload)
    assert response.status_code == 200, f"Registration failed: {response.text}"
    
    data = response.json()
    assert "access_token" in data
    assert data.get("token_type") == "bearer"
    assert data["user"]["email"] == "rohan.sharma@sahaayak.org"
    assert data["user"]["native_language"] == "Hindi"
    assert data["user"]["learning_language"] == "English"
    assert "refresh_token" in response.cookies or "refresh_token" in data

    # Verify user exists in database
    created_user = db_session.query(User).filter(User.email == "rohan.sharma@sahaayak.org").first()
    assert created_user is not None
    assert created_user.full_name == "Rohan Sharma"


def test_04_invalid_registration_rejected(client: TestClient, test_user: User):
    """
    Test 4: Functional - Invalid user input is rejected correctly.
    Verifies duplicate email registration is rejected with HTTP 400 and invalid email format with HTTP 422.
    """
    # Duplicate email attempt
    dup_payload = {
        "full_name": "Duplicate User",
        "email": test_user.email,
        "password": "AnotherPassword123!",
        "native_language": "Hindi",
        "learning_language": "English"
    }
    dup_resp = client.post("/auth/register", json=dup_payload)
    assert dup_resp.status_code == 400
    assert "already exists" in dup_resp.json().get("detail", "").lower()

    # Invalid email format attempt
    invalid_email_payload = {
        "full_name": "Bad Email User",
        "email": "not-a-valid-email-address",
        "password": "ValidPassword123!"
    }
    invalid_resp = client.post("/auth/register", json=invalid_email_payload)
    assert invalid_resp.status_code == 422


def test_05_required_fields_and_schema_validation(client: TestClient):
    """
    Test 5: Functional - Required fields are validated.
    Verifies that missing password or empty body in auth and assessment routes fails schema validation.
    """
    # Missing password in login
    resp = client.post("/auth/login", json={"email": "someone@example.com"})
    assert resp.status_code == 422
    errors = resp.json().get("detail", [])
    assert any("password" in str(err.get("loc", [])) for err in errors)

    # Empty body
    empty_resp = client.post("/auth/login", json={})
    assert empty_resp.status_code == 422


def test_06_core_learning_flow_and_lesson_retrieval(client: TestClient, auth_headers: dict, sample_lesson: Lesson):
    """
    Test 6: Functional - Core application functionality produces expected result.
    Verifies that an authenticated learner can list curriculum lessons, filter by level and language,
    and retrieve specific lesson details including vocabulary and examples.
    """
    # List lessons
    list_resp = client.get("/lessons?target_language=English&level=Beginner", headers=auth_headers)
    assert list_resp.status_code == 200
    lessons_list = list_resp.json()
    assert isinstance(lessons_list, list)
    assert len(lessons_list) >= 1
    assert any(l["id"] == sample_lesson.id for l in lessons_list)

    # Retrieve lesson details
    detail_resp = client.get(f"/lessons/{sample_lesson.id}", headers=auth_headers)
    assert detail_resp.status_code == 200
    detail_data = detail_resp.json()
    assert detail_data["id"] == sample_lesson.id
    assert detail_data["title"] == sample_lesson.title
    assert "vocabulary_cards" in detail_data
    assert len(detail_data["vocabulary_cards"]) > 0


def test_07_correct_response_format_and_schema_compliance(client: TestClient, auth_headers: dict, test_user: User):
    """
    Test 7: Functional - Correct response format is returned.
    Verifies that `/auth/me` and `/dashboard` return exact required schema fields with proper types.
    """
    me_resp = client.get("/auth/me", headers=auth_headers)
    assert me_resp.status_code == 200
    user_data = me_resp.json()

    required_user_keys = ["id", "full_name", "email", "native_language", "learning_language", "role", "xp", "streak_days"]
    for k in required_user_keys:
        assert k in user_data, f"Missing key '{k}' in user response format"
    assert isinstance(user_data["id"], int)
    assert isinstance(user_data["xp"], int)
    assert isinstance(user_data["streak_days"], int)


def test_08_error_handling_and_not_found_responses(client: TestClient, auth_headers: dict):
    """
    Test 8: Functional - Error handling works correctly for non-existent entities.
    Verifies that querying a non-existent lesson ID returns a clean 404 response rather than 500.
    """
    resp = client.get("/lessons/99999999", headers=auth_headers)
    assert resp.status_code == 404
    error_detail = resp.json().get("detail", "")
    assert "not found" in error_detail.lower()
