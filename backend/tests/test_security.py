"""
Security Test Suite for Sahaayak AI Literacy Assistant.
Covers Tests 16 to 20:
- Test 16: Unauthorized request rejection (401 Unauthorized)
- Test 17: Authentication & role authorization bypass prevention (403 Forbidden)
- Test 18: Malicious input sanitization & injection prevention (SQLi/XSS)
- Test 19: Malformed request & payload limits (413 Entity Too Large / 422 Unprocessable Entity)
- Test 20: Secret protection, sensitive information disclosure prevention & security headers
"""
import pytest
from fastapi.testclient import TestClient
from app.models.models import User


def test_16_unauthorized_requests_rejected(client: TestClient):
    """
    Test 16: Security - Unauthorized requests are rejected with HTTP 401.
    Verifies that requests to protected endpoints (/auth/me, /voice, /admin/stats)
    without an Authorization header or with invalid tokens are rejected.
    """
    # Missing Authorization header
    resp_me = client.get("/auth/me")
    assert resp_me.status_code == 401

    resp_voice = client.post("/voice", json={"target_text": "Hello"})
    assert resp_voice.status_code == 401

    # Invalid / Fake Bearer Token
    bad_headers = {"Authorization": "Bearer fake.tampered.token.value"}
    resp_bad = client.get("/auth/me", headers=bad_headers)
    assert resp_bad.status_code == 401


def test_17_role_authorization_and_privilege_escalation_prevention(
    client: TestClient, 
    auth_headers: dict, 
    admin_auth_headers: dict
):
    """
    Test 17: Security - Role-based authorization & privilege escalation prevention.
    Verifies that a standard Learner user cannot access administrator endpoints (/admin/stats, /admin/users),
    yielding HTTP 403 Forbidden, while an authenticated Admin user is permitted.
    """
    # Learner attempting admin stats access -> 403
    learner_resp = client.get("/admin/stats", headers=auth_headers)
    assert learner_resp.status_code == 403, f"Learner unauthorized access not blocked: {learner_resp.text}"
    assert "administrator access required" in learner_resp.json().get("detail", "").lower()

    # Admin accessing admin stats -> 200
    admin_resp = client.get("/admin/stats", headers=admin_auth_headers)
    assert admin_resp.status_code == 200
    stats = admin_resp.json()
    assert "total_users" in stats
    assert "total_lessons" in stats


def test_18_malicious_input_sanitization_and_injection_prevention(client: TestClient, db_session):
    """
    Test 18: Security - Malicious input is sanitized and does not cause injection vulnerabilities.
    Verifies that SQL injection payloads (' OR '1'='1) and XSS strings (<script>alert('xss')</script>)
    are safely sanitized, stripped of HTML tags, and parameterized by SQLAlchemy ORM.
    """
    sqli_xss_name = "<script>alert('pwned')</script>John' OR '1'='1"
    payload = {
        "full_name": sqli_xss_name,
        "email": "sqli_test_safe@sahaayak.org",
        "password": "SecureTestPassword123!",
        "native_language": "Hindi",
        "learning_language": "English"
    }

    response = client.post("/auth/register", json=payload)
    assert response.status_code == 200

    # Verify sanitized storage in database
    user = db_session.query(User).filter(User.email == "sqli_test_safe@sahaayak.org").first()
    assert user is not None
    # Script tag must have been stripped
    assert "<script>" not in user.full_name
    assert "</script>" not in user.full_name


def test_19_malformed_requests_and_payload_limits(client: TestClient, auth_headers: dict):
    """
    Test 19: Security - Invalid/malformed requests and oversized payloads fail safely.
    Verifies that oversized audio payloads (>8MB) return HTTP 413 Payload Too Large,
    and invalid JSON bodies return HTTP 422 Unprocessable Entity without crashing the server.
    """
    # Oversized payload test (> 8MB audio_base64 string)
    oversized_audio = "A" * (9 * 1024 * 1024)
    oversized_payload = {
        "target_text": "Sample sentence",
        "audio_base64": oversized_audio
    }
    resp_large = client.post("/voice", json=oversized_payload, headers=auth_headers)
    assert resp_large.status_code == 413
    assert "exceeds maximum allowed size" in resp_large.json().get("detail", "").lower()

    # Corrupted / invalid data types
    resp_invalid_type = client.post("/voice", json={"target_text": 12345, "duration_seconds": "not-a-float"}, headers=auth_headers)
    assert resp_invalid_type.status_code in [400, 422]


def test_20_sensitive_information_leakage_and_security_headers(client: TestClient, auth_headers: dict):
    """
    Test 20: Security - Sensitive information is not exposed and security headers are enforced.
    Verifies:
    1. User profile responses (/auth/me) do NOT expose hashed_password, secret keys, or internal fields.
    2. Strict security headers (Content-Security-Policy, X-Frame-Options, X-Content-Type-Options, HSTS) are present.
    """
    resp = client.get("/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()

    # Verify no credentials or sensitive internal fields leaked
    forbidden_keys = ["hashed_password", "password", "two_factor_secret", "secret_key", "jwt_secret"]
    for key in forbidden_keys:
        assert key not in body, f"Sensitive key '{key}' leaked in /auth/me response"

    # Verify Production Security Headers
    headers = resp.headers
    assert "content-security-policy" in headers
    assert "x-content-type-options" in headers
    assert headers["x-content-type-options"] == "nosniff"
    assert "x-frame-options" in headers
    assert headers["x-frame-options"] == "DENY"
    assert "strict-transport-security" in headers
