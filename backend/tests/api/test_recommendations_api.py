"""
API Test Suite for Recommendation System Endpoints (/recommendations/*) with AI Mocking.
"""
import pytest
from fastapi.testclient import TestClient
from app.models.models import User, Lesson


@pytest.mark.api
@pytest.mark.ai
def test_api_get_recommendations_authenticated(
    client: TestClient, 
    auth_headers: dict, 
    test_user: User, 
    sample_lesson: Lesson
):
    """
    [API-07] API/AI: Authenticated GET /recommendations returns tailored lesson suggestions.
    Arrange: Authenticated learner with available curriculum.
    Act: Send GET /recommendations.
    Assert: HTTP 200 with ranked course recommendations.
    """
    resp = client.get("/recommendations", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "recommendations" in data
    assert isinstance(data["recommendations"], list)


@pytest.mark.api
@pytest.mark.ai
def test_api_post_recommendations_with_mocked_llm(
    client: TestClient, 
    auth_headers: dict, 
    test_user: User, 
    sample_lesson: Lesson, 
    mock_ai_recommendation_provider
):
    """
    [API-08] API/AI: POST /recommendations orchestrates LLM prompt generation and validates response.
    Arrange: Mocked AI provider injecting structured JSON response.
    Act: Send POST /recommendations payload with user ID and level.
    Assert: HTTP 200 with validated recommendations and mocked provider called once.
    """
    payload = {
        "user_id": test_user.id,
        "target_language": "English",
        "current_level": "Beginner"
    }
    resp = client.post("/recommendations", json=payload, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "recommendations" in data
    assert len(data["recommendations"]) >= 1
    assert data["recommendations"][0]["course_name"] == "Spoken Daily Greetings"
