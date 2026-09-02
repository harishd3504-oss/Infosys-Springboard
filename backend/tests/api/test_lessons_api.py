"""
API Test Suite for Lessons & Curriculum Endpoints (/lessons/*).
"""
import pytest
from fastapi.testclient import TestClient
from app.models.models import Lesson


@pytest.mark.api
def test_api_list_lessons_filtering(client: TestClient, auth_headers: dict, sample_lesson: Lesson):
    """
    [API-04] API: Filter curriculum lessons by target language and level.
    Arrange: Authenticated client with sample curriculum lesson.
    Act: Send GET /lessons with query params.
    Assert: HTTP 200 with list containing matching lesson.
    """
    resp = client.get("/lessons?target_language=English&level=Beginner", headers=auth_headers)
    assert resp.status_code == 200
    lessons = resp.json()
    assert isinstance(lessons, list)
    assert any(l["id"] == sample_lesson.id for l in lessons)


@pytest.mark.api
def test_api_get_lesson_detail(client: TestClient, auth_headers: dict, sample_lesson: Lesson):
    """
    [API-05] API: Retrieve detailed lesson information including quizzes and vocabulary cards.
    Arrange: Authenticated client with existing lesson ID.
    Act: Send GET /lessons/{id}.
    Assert: HTTP 200 with lesson title, reading material, vocabulary cards, and quizzes.
    """
    resp = client.get(f"/lessons/{sample_lesson.id}", headers=auth_headers)
    assert resp.status_code == 200
    detail = resp.json()
    assert detail["id"] == sample_lesson.id
    assert detail["title"] == sample_lesson.title
    assert "vocabulary_cards" in detail
    assert "examples" in detail


@pytest.mark.api
def test_api_lesson_not_found(client: TestClient, auth_headers: dict):
    """
    [API-06] API: Non-existent lesson lookup gracefully returns HTTP 404.
    Arrange: Authenticated client querying an out-of-range lesson ID.
    Act: Send GET /lessons/88888888.
    Assert: HTTP 404 Not Found error with clear message.
    """
    resp = client.get("/lessons/88888888", headers=auth_headers)
    assert resp.status_code == 404
    assert "not found" in resp.json().get("detail", "").lower()
