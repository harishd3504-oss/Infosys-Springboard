import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_full_system():
    print("=" * 65)
    print("STARTING FULL SYSTEM INTEGRATION TEST")
    print("=" * 65)

    # 1. Registration
    timestamp = int(time.time() * 1000)
    user_email = f"learner_{timestamp}@sahaayak.org"
    user_password = "Password123!"

    print(f"\n[1] Registering test user: {user_email}")
    reg_res = client.post("/api/auth/register", json={
        "full_name": "Divya Sharma",
        "email": user_email,
        "password": user_password,
        "native_language": "Tamil",
        "age": 28
    })
    assert reg_res.status_code == 200, f"Registration failed: {reg_res.text}"
    auth_data = reg_res.json()
    token = auth_data.get("token") or auth_data.get("access_token")
    assert token, "No token returned upon registration"
    headers = {"Authorization": f"Bearer {token}"}
    print("[OK] Registration successful, token acquired.")

    # 2. Login
    print(f"\n[2] Testing login for: {user_email}")
    login_res = client.post("/api/auth/login", json={
        "email": user_email,
        "password": user_password
    })
    assert login_res.status_code == 200, f"Login failed: {login_res.text}"
    login_data = login_res.json()
    assert login_data["user"]["email"] == user_email
    print(f"[OK] Login verified. User role: {login_data['user'].get('role', 'Learner')}")

    # 3. Profile & Language Update
    print("\n[3] Testing language switching & database persistence")
    lang_res = client.post("/api/auth/update-language", headers=headers, json={"learning_language": "Hindi"})
    assert lang_res.status_code == 200, f"Language update failed: {lang_res.text}"
    
    prof_res = client.get("/api/auth/profile", headers=headers)
    assert prof_res.status_code == 200
    assert prof_res.json()["learning_language"] == "Hindi", "Profile learning_language did not update to Hindi"
    print("[OK] Language switch to 'Hindi' successfully persisted in database.")

    lang_res2 = client.post("/api/auth/update-language", headers=headers, json={"learning_language": "Gujarati"})
    assert lang_res2.status_code == 200
    prof_res2 = client.get("/api/auth/profile", headers=headers)
    assert prof_res2.json()["learning_language"] == "Gujarati"
    print("[OK] Language switch to 'Gujarati' successfully persisted in database.")

    # 4. Notifications System
    print("\n[4] Testing Notifications System")
    notif_res = client.get("/api/notifications", headers=headers)
    assert notif_res.status_code == 200
    notifs = notif_res.json()
    print(f"[OK] Fetched notifications. Count = {len(notifs)}")

    count_res = client.get("/api/notifications/unread-count", headers=headers)
    assert count_res.status_code == 200
    unread_count = count_res.json()["unread_count"]
    print(f"[OK] Unread notification count = {unread_count}")

    if notifs:
        first_notif_id = notifs[0]["id"]
        read_res = client.patch(f"/api/notifications/{first_notif_id}/read", headers=headers)
        assert read_res.status_code == 200
        print(f"[OK] Marked notification {first_notif_id} as read.")

    mark_all_res = client.patch("/api/notifications/read-all", headers=headers)
    assert mark_all_res.status_code == 200
    count_res2 = client.get("/api/notifications/unread-count", headers=headers)
    assert count_res2.json()["unread_count"] == 0
    print("[OK] All notifications marked as read; unread count is now 0.")

    # 5. Assessment Diagnostic Test (Beginner, Intermediate, Advanced)
    print("\n[5] Testing Assessment Diagnostic Flow across difficulty levels")
    levels_to_test = ["Beginner", "Intermediate", "Advanced"]

    for lvl in levels_to_test:
        print(f"--- Submitting Assessment for Level: {lvl} (Language: Gujarati) ---")
        ass_payload = {
            "level": lvl,
            "target_language": "Gujarati",
            "reading_answers": {"q1": "Answer A", "q2": "Answer B"},
            "writing_response": {"w1": "Written text sample"},
            "vocab_answers": {"v1": "Vocab A", "v2": "Vocab B"},
            "listening_answers": {"l1": "Listen A", "l2": "Listen B"},
            "speaking_accuracy": 88.5
        }
        res = client.post("/api/assessment", headers=headers, json=ass_payload)
        assert res.status_code == 200, f"Assessment evaluation failed for {lvl}: {res.text}"
        data = res.json()
        score = data.get("total_score") if "total_score" in data else data.get("overallScore", 0)
        assert score >= 0
        assert data["assigned_level"] in ["Beginner", "Intermediate", "Advanced"]
        print(f"[OK] {lvl} assessment scored: {score}% -> Assigned Level: {data['assigned_level']}")

    # 6. Learning Path Generation
    print("\n[6] Testing Personalized Learning Path Retrieval")
    path_res = client.get("/api/learning-path", headers=headers)
    assert path_res.status_code == 200, f"Learning path failed: {path_res.text}"
    path_data = path_res.json()
    assert "modules" in path_data or "path" in path_data or isinstance(path_data, list)
    print(f"[OK] Personalized Learning Path generated successfully.")

    # 7. Lessons Catalog & Attempts
    print("\n[7] Testing Lessons Catalog & Quiz Attempt Submission")
    lessons_res = client.get("/api/lessons?language=Gujarati", headers=headers)
    assert lessons_res.status_code == 200
    lessons_list = lessons_res.json()
    assert len(lessons_list) > 0, "No lessons retrieved"
    first_lesson_id = lessons_list[0]["id"]

    # Submit lesson attempt
    attempt_res = client.post(f"/api/lessons/{first_lesson_id}/attempt", headers=headers, json={
        "answers": [{"quiz_id": 1, "user_answer": "Option 1"}],
        "time_taken_seconds": 45
    })
    assert attempt_res.status_code == 200
    print(f"[OK] Lesson {first_lesson_id} attempt evaluated.")

    # Mark completed
    comp_res = client.post(f"/api/lessons/{first_lesson_id}/complete", headers=headers, json={"score": 95.0})
    assert comp_res.status_code == 200
    print(f"[OK] Lesson {first_lesson_id} completed.")

    # 8. Reports API with IST timestamp
    print("\n[8] Testing Reports API with IST Timezone")
    rep_res = client.get("/api/reports", headers=headers)
    assert rep_res.status_code == 200
    rep_data = rep_res.json()
    assert "IST" in rep_data["date_time_generated"]
    print(f"[OK] Verified Reports API IST Timestamp: {rep_data['date_time_generated']}")

    print("\n" + "=" * 65)
    print("ALL FULL SYSTEM INTEGRATION TESTS PASSED SUCCESSFULLY! (100% OK)")
    print("=" * 65 + "\n")

if __name__ == "__main__":
    test_full_system()
