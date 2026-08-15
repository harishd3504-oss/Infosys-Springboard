import os
import sys
import time

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_comprehensive_verification():
    print("=" * 60)
    print("SAHAAYAK AI LITERACY PLATFORM - COMPREHENSIVE VERIFICATION")
    print("=" * 60)

    # 1. Health & Security Headers
    print("\n[1] Testing Health Endpoint & Security Headers...")
    r = client.get("/api/health")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    assert r.headers.get("x-content-type-options") == "nosniff"
    assert r.headers.get("x-frame-options") == "DENY"
    print("    [PASS] Health check and security headers verified")

    # 2. Registration & Authentication
    print("\n[2] Testing Registration & Token Generation...")
    timestamp = int(time.time() * 1000)
    test_user_email = f"learner_{timestamp}@sahaayak.org"
    reg_payload = {
        "fullName": "Priya Sharma",
        "email": test_user_email,
        "password": "SecurePassword123!",
        "nativeLanguage": "Tamil",
        "targetLanguage": "English"
    }
    r = client.post("/api/auth/register", json=reg_payload)
    assert r.status_code == 200, f"Registration failed: {r.text}"
    data = r.json()
    token = data.get("access_token") or data.get("token")
    assert token, "Token not received upon registration"
    headers = {"Authorization": f"Bearer {token}"}
    print(f"    [PASS] User registered: {test_user_email}")

    # 3. User Profile & State Check
    print("\n[3] Testing User Profile & Initial Zero-State...")
    r = client.get("/api/auth/me", headers=headers)
    assert r.status_code == 200
    user_me = r.json()
    assert user_me["streak_days"] == 0, f"Expected streak 0, got {user_me['streak_days']}"
    assert user_me["xp"] == 0, f"Expected xp 0, got {user_me['xp']}"
    assert user_me["learning_language"] == "English"
    assert user_me["native_language"] == "Tamil"
    print("    [PASS] Profile authenticated and initialized with zero-state")

    # 4. Profile Updates (Language and Level)
    print("\n[4] Testing Profile Updates...")
    r = client.post("/api/auth/update-language", headers=headers, json={"learning_language": "Hindi"})
    assert r.status_code == 200
    r = client.post("/api/auth/update-level", headers=headers, json={"level": "Intermediate"})
    assert r.status_code == 200
    r = client.get("/api/auth/me", headers=headers)
    assert r.json()["learning_language"] == "Hindi"
    assert r.json()["current_level"] == "Intermediate"
    print("    [PASS] Language and Level updated successfully")

    # 5. Progress Tracking & Dynamic Achievements
    print("\n[5] Testing Progress Tracking & Dynamic Badges...")
    r = client.get("/api/progress", headers=headers)
    assert r.status_code == 200
    prog = r.json()
    assert "achievements" in prog
    assert len(prog["achievements"]) >= 5
    assert prog["streak_days"] == 0
    assert prog["xp"] == 0
    print(f"    [PASS] Progress tracking verified with {len(prog['achievements'])} achievements")

    # 6. Performance Reports with Live Timestamp
    print("\n[6] Testing Performance Report Generation...")
    r = client.get("/api/reports", headers=headers)
    assert r.status_code == 200
    rep = r.json()
    assert rep["streak_days"] == 0
    assert "generated_at" in rep
    assert "date_time_generated" in rep
    assert len(rep["skill_breakdown"]) == 5
    print(f"    [PASS] Performance report verified: timestamp={rep['date_time_generated']}")

    # 7. AI Regional Literacy Tutor
    print("\n[7] Testing Multilingual AI Literacy Assistant...")
    r = client.post("/api/tutor/ask", headers=headers, json={
        "message": "Explain how to practice literacy reading",
        "language": "Tamil"
    })
    assert r.status_code == 200
    ai_data = r.json()
    assert "answer" in ai_data
    assert "Tamil" in ai_data.get("source", "")
    print(f"    [PASS] AI Tutor responded with source: {ai_data.get('source')}")

    # 8. Lessons catalog retrieval
    print("\n[8] Testing Lessons Catalog...")
    r = client.get("/api/lessons", headers=headers)
    assert r.status_code == 200
    lessons = r.json()
    print(f"    [PASS] Retrieved {len(lessons)} curriculum lessons")

    print("\n" + "=" * 60)
    print("ALL 8 FULL-SYSTEM TEST SUITES PASSED FLAWLESSLY! (100% OK)")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    run_comprehensive_verification()
