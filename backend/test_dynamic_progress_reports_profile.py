import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_dynamic_features():
    print("=" * 65)
    print("TESTING DYNAMIC ACHIEVEMENTS, REPORTS, AND PROFILE PHOTO UPLOADS")
    print("=" * 65)

    timestamp = int(time.time() * 1000)
    
    # ---------------------------------------------------------
    # USER 1: New Learner with 0 completed lessons initially
    # ---------------------------------------------------------
    email1 = f"learner_dyn1_{timestamp}@sahaayak.org"
    print(f"\n[1] Registering User 1: {email1}")
    res1 = client.post("/api/auth/register", json={
        "fullName": "Priya Sharma",
        "email": email1,
        "password": "Password123!",
        "preferredLanguage": "Hindi"
    })
    assert res1.status_code == 200, f"Registration failed: {res1.text}"
    token1 = res1.json().get("token") or res1.json().get("access_token")
    headers1 = {"Authorization": f"Bearer {token1}"}
    print("[OK] User 1 registered successfully.")

    # 1.1 Check initial progress & achievements
    print("\n[2] Checking initial dynamic progress & locked achievements for User 1...")
    p_res1 = client.get("/api/progress", headers=headers1)
    assert p_res1.status_code == 200, f"Failed to get progress: {p_res1.text}"
    p_data1 = p_res1.json()
    assert p_data1["lessons_completed"] == 0, f"Expected 0 lessons, got {p_data1['lessons_completed']}"
    unlocked_codes1 = [a["code"] for a in p_data1["achievements"] if a["is_unlocked"]]
    print(f"[OK] Initial state: lessons_completed={p_data1['lessons_completed']}, XP={p_data1['xp']}")
    print(f"     Unlocked badges ({len(unlocked_codes1)}): {unlocked_codes1}")

    # 1.2 Check initial reports for User 1
    print("\n[3] Checking dynamic reports API for User 1...")
    r_res1 = client.get("/api/reports", headers=headers1)
    assert r_res1.status_code == 200, f"Reports API failed: {r_res1.text}"
    r_data1 = r_res1.json()
    assert r_data1["lessons_completed"] == 0
    assert "Priya Sharma" in r_data1["tutor_remarks"] or r_data1["learner_name"] == "Priya Sharma"
    assert "IST" in r_data1["date_time_generated"], f"Expected IST in timestamp, got {r_data1['date_time_generated']}"
    print(f"[OK] Report generated for {r_data1['learner_name']}: Level={r_data1['current_level']}, IST Timestamp={r_data1['date_time_generated']}")
    print(f"     Tutor Remarks: {r_data1['tutor_remarks'][:80].encode('ascii', 'replace').decode('ascii')}...")

    # 1.3 Test profile picture upload (Multipart PNG)
    print("\n[4] Testing profile picture upload (PNG image)...")
    fake_png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc`\x00\x00\x00\x02\x00\x01H\xaf\xa4q\x00\x00\x00\x00IEND\xaeB`\x82"
    files = {"file": ("avatar.png", fake_png, "image/png")}
    up_res = client.post("/api/auth/upload-photo", headers=headers1, files=files)
    assert up_res.status_code == 200, f"Upload failed: {up_res.text}"
    up_data = up_res.json()
    assert up_data["profile_photo"] is not None
    print(f"[OK] Profile photo uploaded successfully: {up_data['profile_photo']}")

    # Check persistence in /auth/me
    me_res = client.get("/api/auth/me", headers=headers1)
    assert me_res.status_code == 200
    assert me_res.json()["profile_photo"] == up_data["profile_photo"]
    print("[OK] Profile photo persistence verified across /auth/me.")

    # 1.4 Complete a lesson & take assessment
    print("\n[5] Completing a lesson quiz to test dynamic achievement unlocking...")
    less_res = client.get("/api/lessons?language=Hindi", headers=headers1)
    lessons = less_res.json()
    if lessons:
        lesson_id = lessons[0]["id"]
        comp_res = client.post(f"/api/lessons/{lesson_id}/complete", headers=headers1, json={
            "score": 100.0,
            "accuracy": 100.0,
            "xp_earned": 50
        })
        print(f"[OK] Completed Lesson {lesson_id}: status={comp_res.status_code}")

    # Complete diagnostic assessment
    print("\n[6] Submitting diagnostic assessment for User 1...")
    ass_res = client.post("/api/assessment", headers=headers1, json={
        "level": "Beginner",
        "reading_answers": {"q1": "To read and walk", "q2": "6:00 AM", "q3": "Warm water", "q4": "News passage", "q5": "Community workshop"},
        "writing_response": {"w1": "I am learning Hindi.", "w2": "Food", "w3": "Sunny", "w4": "Namaste", "w5": "Family"},
        "vocab_answers": {"v1": "किताब", "v2": "नाश्ता", "v3": "आनंदित", "v4": "ठंडा", "v5": "स्कूल"},
        "listening_answers": {"l1": "सहायक एआई साक्षरता मंच में आपका स्वागत है।", "l2": "सुप्रभात", "l3": "किताबें", "l4": "ज्ञान", "l5": "रोज़"},
        "speaking_accuracy": 92.0
    })
    assert ass_res.status_code == 200
    print("[OK] Assessment submitted.")

    # Re-check progress & dynamic achievements
    print("\n[7] Re-evaluating dynamic progress and achievements...")
    p_res2 = client.get("/api/progress", headers=headers1)
    p_data2 = p_res2.json()
    unlocked_codes2 = [a["code"] for a in p_data2["achievements"] if a["is_unlocked"]]
    print(f"[OK] Updated state: lessons_completed={p_data2['lessons_completed']}, XP={p_data2['xp']}")
    print(f"     Unlocked badges ({len(unlocked_codes2)}): {unlocked_codes2}")
    assert p_data2["lessons_completed"] >= 1, "Lesson completion count did not update"

    print("\n=======================================================")
    print("ALL DYNAMIC PROGRESS, REPORTS & PROFILE TESTS PASSED!")
    print("=======================================================\n")

if __name__ == "__main__":
    test_dynamic_features()
