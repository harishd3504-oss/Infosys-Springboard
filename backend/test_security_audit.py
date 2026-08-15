import requests
import sys

BASE_URL = "http://localhost:8000/api"

def run_tests():
    print("--- 1. Testing Health Check ---", flush=True)
    r = requests.get(f"{BASE_URL}/health", timeout=5)
    assert r.status_code == 200, f"Health check failed: {r.text}"
    print("[OK] Health Check Passed:", r.json(), flush=True)

    print("\n--- 2. Testing Security Headers ---", flush=True)
    headers = r.headers
    print("X-Content-Type-Options:", headers.get("X-Content-Type-Options"), flush=True)
    print("X-Frame-Options:", headers.get("X-Frame-Options"), flush=True)
    print("X-XSS-Protection:", headers.get("X-XSS-Protection"), flush=True)
    print("X-RateLimit-Limit:", headers.get("X-RateLimit-Limit"), flush=True)
    print("X-RateLimit-Remaining:", headers.get("X-RateLimit-Remaining"), flush=True)
    assert headers.get("X-Content-Type-Options") == "nosniff"
    assert headers.get("X-Frame-Options") == "DENY"
    assert headers.get("X-XSS-Protection") == "1; mode=block"
    print("[OK] Security Headers Verified!", flush=True)

    print("\n--- 3. Testing Admin Login & JWT ---", flush=True)
    r = requests.post(f"{BASE_URL}/auth/login", json={
        "email": "admin@sahaayak.org",
        "password": "admin123"
    }, timeout=5)
    assert r.status_code == 200, f"Login failed: {r.text}"
    data = r.json()
    token = data.get("access_token") or data.get("token")
    assert token, "Token not returned"
    print("[OK] Admin Login Passed, user role:", data.get("user", {}).get("role"), flush=True)

    print("\n--- 4. Testing Protected Profile Endpoint ---", flush=True)
    r = requests.get(f"{BASE_URL}/auth/profile", headers={"Authorization": f"Bearer {token}"}, timeout=5)
    assert r.status_code == 200, f"Profile failed: {r.text}"
    print("[OK] Profile Fetch Passed:", r.json().get("email"), flush=True)

    print("\n--- 5. Testing Invalid Login Defense ---", flush=True)
    r = requests.post(f"{BASE_URL}/auth/login", json={
        "email": "fake@example.com",
        "password": "wrongpassword"
    }, timeout=5)
    assert r.status_code == 401, f"Expected 401, got: {r.status_code}"
    print("[OK] Invalid Login Correctly Rejected with 401!", flush=True)

    print("\n--- 6. Testing Diagnostic Questions (10 languages) ---", flush=True)
    for lang in ["Tamil", "Hindi", "Telugu", "Kannada", "Malayalam", "Marathi", "Gujarati", "Bengali", "Punjabi", "English"]:
        r = requests.get(f"{BASE_URL}/assessment/questions?level=Beginner&language={lang}", headers={"Authorization": f"Bearer {token}"}, timeout=5)
        assert r.status_code == 200, f"Assessment failed for {lang}: {r.status_code}"
    print("[OK] Multilingual Assessment Endpoints Verified for all 10 Languages!", flush=True)

    print("\n--- 7. Testing AI Tutor Chat ---", flush=True)
    r = requests.post(f"{BASE_URL}/tutor/ask", json={
        "message": "Hello tutor",
        "language": "English"
    }, headers={"Authorization": f"Bearer {token}"}, timeout=5)
    assert r.status_code == 200, f"Tutor ask failed: {r.text}"
    print("[OK] AI Tutor Endpoint Passed!", flush=True)

    print("\n==========================================", flush=True)
    print("ALL SECURITY & FUNCTIONALITY TESTS PASSED!", flush=True)
    print("==========================================", flush=True)

if __name__ == "__main__":
    run_tests()
