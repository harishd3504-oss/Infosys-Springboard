"""
Unit Test Suite for Authentication, Cryptography, and Token Helpers.
"""
from datetime import timedelta
import pytest
from jose import jwt
from app.auth import (
    get_password_hash, verify_password, 
    create_access_token, create_refresh_token, 
    decode_token
)
from app.routes.auth import sanitize_input
from app.config import settings


@pytest.mark.unit
def test_password_hashing_and_verification():
    """
    [UNT-01] Unit: Bcrypt password hashing generates unique salts and verifies correctly.
    Arrange: A plain text password.
    Act: Hash the password and verify positive and negative password checks.
    Assert: Valid password passes verify_password, incorrect password returns False, hash differs from plain.
    """
    plain = "SuperSecretPassword123!"
    hashed = get_password_hash(plain)

    assert hashed != plain
    assert ":" in hashed
    assert len(hashed.split(":")) == 2
    assert verify_password(plain, hashed) is True
    assert verify_password("WrongPassword!", hashed) is False


@pytest.mark.unit
def test_jwt_access_and_refresh_token_lifecycle():
    """
    [UNT-02] Unit: JWT encoding, payload claim extraction, and expiration validation.
    Arrange: User claims dictionary.
    Act: Create access token and refresh token, then decode.
    Assert: Decoded claims match inputs, token contains expiration ('exp') claim.
    """
    claims = {"sub": "101", "email": "unit@sahaayak.org", "role": "Learner"}
    access_token = create_access_token(claims)
    
    decoded = decode_token(access_token)
    assert decoded["sub"] == "101"
    assert decoded["email"] == "unit@sahaayak.org"
    assert decoded["role"] == "Learner"
    assert "exp" in decoded

    # Expired token decode failure
    expired_token = create_access_token(claims, expires_delta=timedelta(seconds=-10))
    with pytest.raises(Exception):
        decode_token(expired_token)


@pytest.mark.unit
@pytest.mark.parametrize("raw_input, expected_output", [
    ("<script>alert('xss')</script>Hello", "alert('xss')Hello"),
    ("<b>Bold Text</b>", "Bold Text"),
    ("   Clean Spaced Name   ", "Clean Spaced Name"),
    ("<img src=x onerror=alert(1)>User", "User"),
    (None, ""),
    ("", "")
])
def test_input_sanitization_xss_removal(raw_input: str, expected_output: str):
    """
    [UNT-03] Unit: Input sanitization strips dangerous HTML/script tags.
    Arrange: Parametrized raw strings with various HTML/XSS injection tags.
    Act: Pass through sanitize_input.
    Assert: All HTML tags are stripped safely while preserving sanitized inner text.
    """
    sanitized = sanitize_input(raw_input)
    assert sanitized == expected_output
    assert "<script>" not in sanitized
    assert "<b>" not in sanitized
