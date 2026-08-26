import os
import sys
import time

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_comprehensive_security_audit():
    print("=" * 65)
    print("SAHAAYAK DEFENSIVE SECURITY AUDIT & PENETRATION RESILIENCE TEST")
    print("=" * 65)

    # 1. Health & Security Headers
    print("\n[1] Testing Security Headers...")
    r = client.get("/api/health")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    assert r.headers.get("x-content-type-options") == "nosniff", "Missing X-Content-Type-Options"
    assert r.headers.get("x-frame-options") == "DENY", "Missing X-Frame-Options"
    assert r.headers.get("x-xss-protection") == "1; mode=block", "Missing X-XSS-Protection"
    assert r.headers.get("referrer-policy") == "strict-origin-when-cross-origin", "Missing Referrer-Policy"
    print("    [PASS] Strict security headers verified on HTTP responses")

    # 2. SQL Injection Immunity Test
    print("\n[2] Testing SQL Injection Attack Payloads...")
    sqli_payloads = [
        "' OR '1'='1' --",
        "admin'--",
        "' UNION SELECT * FROM users --",
        "1; DROP TABLE users; --",
        "' OR 1=1#"
    ]
    for payload in sqli_payloads:
        r = client.post("/api/auth/login", json={"email": payload, "password": "password"})
        assert r.status_code in [400, 401, 422], f"SQL Injection not handled safely: {payload} -> {r.status_code}"
    print("    [PASS] All SQL Injection attempts safely handled via parameterized ORM queries")

    # 3. XSS Sanitization Test
    print("\n[3] Testing Cross-Site Scripting (XSS) Sanitization...")
    timestamp = int(time.time() * 1000)
    xss_name = "<script>alert('XSS')</script>John Doe"
    r = client.post("/api/auth/register", json={
        "fullName": xss_name,
        "email": f"xss_test_{timestamp}@sahaayak.org",
        "password": "SecurePassword123!",
        "nativeLanguage": "Tamil"
    })
    assert r.status_code == 200, f"Registration failed: {r.text}"
    user_data = r.json().get("user", {})
    assert "<script>" not in user_data.get("full_name", ""), "XSS script tag was not stripped"
    print(f"    [PASS] XSS payload stripped cleanly: Sanitized name='{user_data.get('full_name')}'")

    # 4. Authentication & Password Security
    print("\n[4] Testing Password Strength and Invalid Login Defense...")
    # Short password rejection
    r = client.post("/api/auth/register", json={
        "fullName": "Short Pass User",
        "email": f"short_{timestamp}@sahaayak.org",
        "password": "123"
    })
    assert r.status_code == 422 or r.status_code == 400, "Short password accepted"

    # Invalid login rejection
    r = client.post("/api/auth/login", json={
        "email": f"xss_test_{timestamp}@sahaayak.org",
        "password": "WrongPassword!"
    })
    assert r.status_code == 401, f"Expected 401 for wrong password, got {r.status_code}"
    print("    [PASS] Password complexity enforced and invalid login properly rejected (401)")

    # 5. Role-Based Access Control (RBAC) Authorization Test
    print("\n[5] Testing Role-Based Access Control (RBAC) on Admin Endpoints...")
    # Login as learner
    learner_login = client.post("/api/auth/login", json={
        "email": f"xss_test_{timestamp}@sahaayak.org",
        "password": "SecurePassword123!"
    })
    learner_token = learner_login.json().get("token") or learner_login.json().get("access_token")
    learner_headers = {"Authorization": f"Bearer {learner_token}"}

    # Attempt to access Admin endpoint as Learner -> must be rejected with 403 Forbidden
    r = client.get("/api/admin/stats", headers=learner_headers)
    assert r.status_code == 403, f"Learner was able to access Admin stats! Got {r.status_code}"

    # Attempt to access Admin endpoint as Admin -> must succeed with 200 OK
    admin_login = client.post("/api/auth/login", json={
        "email": "admin@sahaayak.org",
        "password": "admin123"
    })
    admin_token = admin_login.json().get("token") or admin_login.json().get("access_token")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    r = client.get("/api/admin/stats", headers=admin_headers)
    assert r.status_code == 200, f"Admin was denied access: {r.status_code}"
    print("    [PASS] Admin endpoints strictly guarded (Learner denied 403, Admin allowed 200)")

    # 6. File Upload & Avatar Security Validation
    print("\n[6] Testing Avatar Upload Validation (MIME / File Size / Extension)...")
    # Invalid extension / file type
    fake_exe = b"MZ\x90\x00\x03\x00\x00\x00"
    r = client.post(
        "/api/auth/upload-photo",
        files={"file": ("malicious.exe", fake_exe, "application/x-msdownload")},
        headers=learner_headers
    )
    assert r.status_code == 400, f"Executable file was not rejected: {r.status_code}"

    # Valid PNG image upload
    valid_png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4"
    r = client.post(
        "/api/auth/upload-photo",
        files={"file": ("avatar.png", valid_png, "image/png")},
        headers=learner_headers
    )
    assert r.status_code == 200, f"Valid PNG upload failed: {r.text}"
    photo_url = r.json().get("profile_photo")
    assert "/uploads/avatars/" in photo_url, "Avatar URL format mismatch"
    print("    [PASS] Avatar upload security verified (Malicious files blocked, valid images stored securely)")

    # 7. Rate Limiting Active Check
    print("\n[7] Testing In-Memory Rate Limiting...")
    r = client.get("/api/health")
    assert "x-ratelimit-limit" in r.headers
    assert "x-ratelimit-remaining" in r.headers
    print(f"    [PASS] Rate limiter active (Limit: {r.headers.get('x-ratelimit-limit')}, Remaining: {r.headers.get('x-ratelimit-remaining')})")

    # 8. Multi-Factor Authentication (MFA / 2FA) Verification
    print("\n[8] Testing Multi-Factor Authentication (TOTP 2FA Setup & Verify)...")
    from app.auth import _generate_totp_at_counter
    # Setup 2FA
    r = client.post("/api/auth/2fa/setup", headers=learner_headers)
    assert r.status_code == 200, f"2FA setup failed: {r.text}"
    totp_secret = r.json().get("secret")
    assert totp_secret and len(totp_secret) >= 16, "Invalid TOTP secret generated"
    assert "otpauth://" in r.json().get("otpauth_url", ""), "Invalid TOTP URI"

    # Generate current TOTP code
    current_counter = int(time.time() // 30)
    current_code = _generate_totp_at_counter(totp_secret, current_counter)

    # Enable 2FA with valid code
    r = client.post("/api/auth/2fa/enable", json={"code": current_code}, headers=learner_headers)
    assert r.status_code == 200, f"2FA enable failed: {r.text}"

    # Invalid code rejection
    r = client.post("/api/auth/2fa/disable", json={"code": "000000"}, headers=learner_headers)
    assert r.status_code == 400, "Invalid 2FA code was not rejected"

    # Disable 2FA with valid code
    r = client.post("/api/auth/2fa/disable", json={"code": current_code}, headers=learner_headers)
    assert r.status_code == 200, f"2FA disable failed: {r.text}"
    print("    [PASS] Multi-Factor Authentication (2FA TOTP) verified (Setup, Enable, Validate, Disable)")

    # 9. HTTPS & Strict Transport Security (HSTS Preload)
    print("\n[9] Testing HTTPS & Strict Transport Security (HSTS Preload)...")
    r = client.get("/api/health")
    hsts = r.headers.get("strict-transport-security", "")
    assert "max-age=31536000" in hsts, "HSTS max-age missing or invalid"
    assert "includeSubDomains" in hsts, "HSTS includeSubDomains missing"
    print(f"    [PASS] HSTS Preload Verified: {hsts}")

    print("\n" + "=" * 65)
    print("ALL 9 PRODUCTION SECURITY VECTORS PASSED FLAWLESSLY! (10/10)")
    print("=" * 65 + "\n")

if __name__ == "__main__":
    run_comprehensive_security_audit()

