"""
Security Test Suite for Injection Prevention, Payload Limits, CSP Headers, and Secret Redaction.
"""
import pytest
from fastapi.testclient import TestClient
from app.models.models import User


@pytest.mark.security
@pytest.mark.parametrize("malicious_name", [
    ("Admin' OR '1'='1"),
    ("<script>alert(document.cookie)</script>Learner"),
    ("<img src=x onerror=javascript:alert(1)>"),
    ("Robert'); DROP TABLE users;--")
])
def test_security_sqli_xss_injection_payloads(client: TestClient, db_session, malicious_name: str):
    """
    [SEC-04] Security: SQL injection strings and XSS tags in user inputs are neutralized safely.
    Arrange: Parametrized SQLi and XSS payloads in registration request.
    Act: Register new user with malicious string in full_name.
    Assert: HTTP 200 returned, HTML script tags stripped, and ORM parameterization prevents SQL execution.
    """
    email_safe = f"sec_{abs(hash(malicious_name))}@sahaayak.org"
    payload = {
        "full_name": malicious_name,
        "email": email_safe,
        "password": "SecurePassword123!",
        "native_language": "Hindi",
        "learning_language": "English"
    }
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 200

    saved_user = db_session.query(User).filter(User.email == email_safe).first()
    assert saved_user is not None
    assert "<script>" not in saved_user.full_name
    assert "javascript:" not in saved_user.full_name


@pytest.mark.security
def test_security_oversized_payload_rejection(client: TestClient, auth_headers: dict):
    """
    [SEC-05] Security: Oversized audio payloads (> 8MB) return HTTP 413 Payload Too Large.
    Arrange: Audio payload string larger than 8MB.
    Act: Send POST /voice with oversized base64 string.
    Assert: HTTP 413 returned with clear size limit error message.
    """
    oversized_audio = "X" * (9 * 1024 * 1024)
    payload = {
        "target_text": "Sentence to test size limit",
        "audio_base64": oversized_audio
    }
    resp = client.post("/voice", json=payload, headers=auth_headers)
    assert resp.status_code == 413
    assert "exceeds maximum allowed size" in resp.json().get("detail", "").lower()


@pytest.mark.security
def test_security_headers_and_secret_redaction(client: TestClient, auth_headers: dict):
    """
    [SEC-06] Security: Strict Content-Security-Policy headers enforced and secrets omitted from responses.
    Arrange: Authenticated client request to /auth/me.
    Act: Send GET /auth/me and inspect headers & JSON body.
    Assert: Sensitive fields (hashed_password, 2fa secret) omitted; CSP, HSTS, X-Frame-Options headers present.
    """
    resp = client.get("/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    body = resp.json()

    # Secret redaction check
    for forbidden_key in ["hashed_password", "password", "two_factor_secret", "secret_key"]:
        assert forbidden_key not in body, f"Secret field '{forbidden_key}' exposed in response!"

    # Header hardening check
    headers = resp.headers
    assert "content-security-policy" in headers
    assert "x-content-type-options" in headers
    assert headers["x-content-type-options"] == "nosniff"
    assert "x-frame-options" in headers
    assert headers["x-frame-options"] == "DENY"
    assert "strict-transport-security" in headers
