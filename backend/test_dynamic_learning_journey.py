import os
import sys
import time

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_dynamic_learning_journey():
    print("=" * 70)
    print("TESTING FULLY DYNAMIC & PERSONALIZED LEARNING JOURNEY")
    print("=" * 70)

    ts = int(time.time() * 1000)
    email = f"journey_tester_{ts}@sahaayak.org"
    password = "StrongPassword2026!"

    # 1. Register a new user in Tamil / Beginner
    reg_resp = client.post("/api/auth/register", json={
        "fullName": "Tamil Neo-Learner",
        "email": email,
        "password": password,
        "nativeLanguage": "Tamil",
        "learningLanguage": "Tamil"
    })
    assert reg_resp.status_code == 200, f"Registration failed: {reg_resp.text}"
    token = reg_resp.json().get("token") or reg_resp.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}"}

    # Set user learning language to Tamil explicitly
    client.post("/api/auth/update-language", json={"learning_language": "Tamil"}, headers=headers)

    # 2. Fetch initial Learning Path
    path_resp = client.get("/api/learning-path", headers=headers)
    assert path_resp.status_code == 200, f"Learning path fetch failed: {path_resp.text}"
    path_data = path_resp.json()

    assert path_data["target_language"] == "Tamil", f"Expected Tamil, got {path_data['target_language']}"
    assert path_data["assigned_level"] == "Beginner"
    
    # 3. Verify Dynamic Today's Study Targets
    targets = path_data.get("today_study_targets", [])
    assert len(targets) >= 3, f"Expected at least 3 dynamic study targets, got {len(targets)}"
    
    first_target = targets[0]
    print(f"    [INFO] Initial Target 1: '{first_target['title']}' (Completed={first_target['is_completed']})")
    assert first_target["target_type"] == "lesson"
    assert first_target["is_completed"] == False, "Initial lesson target should be uncompleted"
    initial_target_lesson_id = first_target["lesson_id"]

    # 4. Verify Dynamic Recommended Study Schedule
    schedule = path_data.get("recommended_study_schedule", [])
    assert len(schedule) >= 3, f"Expected at least 3 schedule items, got {len(schedule)}"
    assert any("Tamil" in item["topic"] or "Tamil" in item["focus"] for item in schedule), "Schedule should be personalized to Tamil"
    print(f"    [PASS] Personalized study schedule generated for Tamil Beginner with {len(schedule)} weekly slots.")

    # 5. Complete the first lesson in the curriculum
    print(f"\n[ACTION] Completing first lesson (ID={initial_target_lesson_id})...")
    comp_resp = client.post(f"/api/lessons/{initial_target_lesson_id}/complete", json={}, headers=headers)
    assert comp_resp.status_code == 200, f"Lesson completion failed: {comp_resp.text}"

    # 6. Fetch updated Learning Path after completion
    updated_path_resp = client.get("/api/learning-path", headers=headers)
    assert updated_path_resp.status_code == 200
    updated_data = updated_path_resp.json()

    updated_targets = updated_data.get("today_study_targets", [])
    updated_target_1 = updated_targets[0]
    print(f"    [INFO] Updated Target 1: '{updated_target_1['title']}' (Lesson ID={updated_target_1.get('lesson_id')})")

    # Target 1 should have dynamically advanced to the NEXT pending lesson (or marked completed if it was the only one)
    if updated_target_1.get("lesson_id"):
        assert updated_target_1["lesson_id"] != initial_target_lesson_id or updated_target_1["is_completed"] == True, \
            "Target did not advance to next lesson or mark completed"
    print("    [PASS] Study Target dynamically updated and advanced upon lesson completion.")

    # 7. Verify Module Lesson Node Completion Status
    all_modules = updated_data.get("modules", [])
    found_completed = False
    for mod in all_modules:
        for les in mod.get("lessons", []):
            if les["id"] == initial_target_lesson_id:
                assert les["is_completed"] == True, "Lesson node in module was not marked completed in DB"
                found_completed = True
                break
    assert found_completed, "Completed lesson was not found in modules"
    print("    [PASS] Lesson completion properly persisted and reflected in curriculum timeline.")

    # 8. Verify Language Switch Adaptability (Switch to Hindi)
    print("\n[ACTION] Switching learning language to Hindi...")
    client.post("/api/auth/update-language", json={"learning_language": "Hindi"}, headers=headers)
    hindi_path_resp = client.get("/api/learning-path", headers=headers)
    assert hindi_path_resp.status_code == 200
    hindi_data = hindi_path_resp.json()
    assert hindi_data["target_language"] == "Hindi", f"Expected target_language Hindi, got {hindi_data['target_language']}"
    hindi_schedule = hindi_data.get("recommended_study_schedule", [])
    assert any("Hindi" in item["topic"] or "Hindi" in item["focus"] for item in hindi_schedule), "Schedule failed to adapt to Hindi"
    print("    [PASS] Learning Journey dynamically adapted to Hindi with full personalization.")

    print("\n" + "=" * 70)
    print("ALL DYNAMIC & PERSONALIZED LEARNING JOURNEY TESTS PASSED! (100% OK)")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    test_dynamic_learning_journey()
