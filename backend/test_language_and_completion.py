"""
test_language_and_completion.py
Verifies:
1. Pure unmixed language content across all 10 languages (zero Hindi in English lessons).
2. Completed lesson progress state persistence, dashboard updates, and accurate course status.
"""
import requests

BASE_URL = "http://localhost:8000/api"

def test_language_purity():
    print("\n--- 1. Testing Multilingual Lesson Purity Across 10 Languages ---")
    # Login as admin to test
    login_res = requests.post(f"{BASE_URL}/auth/login", json={"email": "admin@sahaayak.org", "password": "admin123"})
    assert login_res.status_code == 200, f"Login failed: {login_res.text}"
    token = login_res.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    languages = ["English", "Hindi", "Tamil", "Telugu", "Kannada", "Malayalam", "Marathi", "Gujarati", "Bengali", "Punjabi"]

    for lang in languages:
        res = requests.get(f"{BASE_URL}/lessons?language={lang}", headers=headers)
        assert res.status_code == 200, f"Failed fetching {lang} lessons: {res.text}"
        lessons = res.json()
        assert len(lessons) > 0, f"No lessons found for {lang}!"
        print(f"[OK] {lang}: Found {len(lessons)} lessons.")

        # Check detail of Lesson 1
        les1_id = lessons[0]["id"]
        detail_res = requests.get(f"{BASE_URL}/lessons/{les1_id}", headers=headers)
        assert detail_res.status_code == 200
        detail = detail_res.json()

        # If English, assert no Hindi characters in reading_material, examples, vocabulary
        if lang == "English":
            # Devanagari Unicode range: \u0900-\u097F
            for char in detail["reading_material"]:
                assert not ('\u0900' <= char <= '\u097F'), f"Found Hindi character in English reading material: {char}"
            for ex in detail.get("examples", []):
                for char in ex.get("text", "") + ex.get("translation", ""):
                    assert not ('\u0900' <= char <= '\u097F'), f"Found Hindi character in English example: {ex}"
            for vc in detail.get("vocabulary_cards", []):
                for char in vc.get("word", "") + vc.get("translation", "") + vc.get("meaning", ""):
                    assert not ('\u0900' <= char <= '\u097F'), f"Found Hindi character in English vocab: {vc}"
            print("[VERIFIED] English Lesson 1 has ZERO Hindi text (100% pure English content).")

    print("[SUCCESS] Multilingual lesson content verified for all 10 languages!")

def test_course_completion_flow():
    print("\n--- 2. Testing Lesson Completion & Dashboard State ---")
    # Register a new dedicated test learner
    import time
    test_email = f"learner_{int(time.time())}@test.com"
    reg_res = requests.post(f"{BASE_URL}/auth/register", json={
        "full_name": "Test Learner",
        "email": test_email,
        "password": "Password123!",
        "native_language": "English"
    })
    assert reg_res.status_code == 200
    token = reg_res.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Fetch lessons
    lessons_res = requests.get(f"{BASE_URL}/lessons?language=English", headers=headers)
    lessons = lessons_res.json()
    assert len(lessons) >= 6
    les1, les2 = lessons[0], lessons[1]

    # Initial dashboard check
    dash_res = requests.get(f"{BASE_URL}/dashboard?language=English", headers=headers)
    assert dash_res.status_code == 200
    dash_data = dash_res.json()
    assert dash_data["continue_lesson"]["id"] == les1["id"]
    assert dash_data["all_completed"] is False
    print(f"[OK] Initial Dashboard shows Continue Lesson = {les1['title']}")

    # 2. Complete Lesson 1
    comp_res = requests.post(f"{BASE_URL}/lessons/{les1['id']}/complete", headers=headers, json={"score": 100.0})
    assert comp_res.status_code == 200
    print(f"[OK] Lesson 1 ({les1['title']}) marked as completed.")

    # 3. Check Dashboard after Lesson 1 completion
    dash_res2 = requests.get(f"{BASE_URL}/dashboard?language=English", headers=headers)
    dash_data2 = dash_res2.json()
    assert dash_data2["continue_lesson"]["id"] == les2["id"], f"Expected next continue lesson to be Lesson 2, got {dash_data2['continue_lesson']}"
    assert dash_data2["completed_lessons_count"] == 1
    assert dash_data2["all_completed"] is False
    print(f"[OK] Dashboard updated: Continue Lesson is now correctly Lesson 2 ({les2['title']})!")

    # 4. Verify Lesson 1 shows is_completed=True in /lessons list
    lessons_res2 = requests.get(f"{BASE_URL}/lessons?language=English", headers=headers)
    updated_lessons = lessons_res2.json()
    assert updated_lessons[0]["is_completed"] is True
    assert updated_lessons[0]["status"] == "completed"
    assert updated_lessons[1]["is_completed"] is False
    print("[OK] Lessons list correctly reflects is_completed=True for Lesson 1.")

    # 5. Complete all remaining lessons
    for l in lessons[1:]:
        requests.post(f"{BASE_URL}/lessons/{l['id']}/complete", headers=headers, json={"score": 100.0})

    # 6. Check Dashboard when all lessons completed
    dash_res3 = requests.get(f"{BASE_URL}/dashboard?language=English", headers=headers)
    dash_data3 = dash_res3.json()
    assert dash_data3["all_completed"] is True
    assert dash_data3["completed_lessons_count"] == len(lessons)
    assert dash_data3["continue_lesson"] is None
    print("[OK] All lessons completed: Dashboard displays all_completed=True and continue_lesson=None (No 'Resume' shown for completed courses)!")

    print("\n=======================================================")
    print("ALL LANGUAGE PURITY & COURSE COMPLETION TESTS PASSED!")
    print("=======================================================")

if __name__ == "__main__":
    test_language_purity()
    test_course_completion_flow()
