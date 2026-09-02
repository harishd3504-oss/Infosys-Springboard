"""
API Test Suite for Authentication Routes (/auth/*).
"""
import pytest
from fastapi.testclient import TestClient
from app.models.models import User


@pytest.mark.api
@pytest.mark.parametrize("payload, expected_status, detail_substr", [
    (
        {
            "full_name": "API New Learner",
            "email": "api.learner@sahaayak.org",
            "password": "ValidPassword2026!",
            "native_language": "Hindi",
            "learning_language": "English"
        },
        200,
        None
    ),
    (
        {
            "full_name": "Missing Password User",
            "email": "nopassword@sahaayak.org"
        },
        422,
        "password"
    ),
    (
        {
            "full_name": "Invalid Email User",
            "email": "invalid-email-address",
            "password": "ValidPassword2026!"
        },
        422,
        "email"
    )
])
def test_api_register_parametrized(client: TestClient, payload: dict, expected_status: int, detail_substr: str):
    """
    [API-01] API: Parametrized user registration input validation.
    Arrange: Parametrized valid and invalid registration payloads.
    Act: Send POST /auth/register.
    Assert: Expected status code returned and proper validation error generated when invalid.
    """
    response = client.post("/auth/register", json=payload)
    assert response.status_code == expected_status
    if expected_status == 200:
        data = response.json()
        assert "access_token" in data
        assert data["user"]["email"] == payload["email"].lower()
    else:
        assert response.status_code == 422


@pytest.mark.api
def test_api_login_flow(client: TestClient, test_user: User):
    """
    [API-02] API: User login endpoint verifies credentials and issues tokens.
    Arrange: Existing registered test learner.
    Act: Attempt valid login and invalid login requests.
    Assert: Valid login returns 200 with Bearer token, bad password returns 401.
    """
    # Valid Login
    login_payload = {
        "email": test_user.email,
        "password": "ValidSecurePassword123!"
    }
    resp = client.post("/auth/login", json=login_payload)
    assert resp.status_code == 200
    assert "access_token" in resp.json()

    # Invalid Password Login
    bad_payload = {
        "email": test_user.email,
        "password": "IncorrectPassword!"
    }
    bad_resp = client.post("/auth/login", json=bad_payload)
    assert bad_resp.status_code == 401


@pytest.mark.api
def test_api_profile_me(client: TestClient, auth_headers: dict, test_user: User):
    """
    [API-03] API: Authenticated GET /auth/me returns UserOut schema data.
    Arrange: Valid JWT auth headers.
    Act: Send GET /auth/me.
    Assert: HTTP 200 with user profile fields matching UserOut schema.
    """
    resp = client.get("/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == test_user.id
    assert data["email"] == test_user.email
    assert data["full_name"] == test_user.full_name
    assert "hashed_password" not in data
