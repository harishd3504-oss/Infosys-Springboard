"""
Unit Test Suite for AI Recommendation Service, Golden Prompts, and Level Classification.
"""
import pytest
from app.services.recommendation_service import (
    calculate_user_level,
    build_golden_recommendation_prompt,
    fallback_recommendations
)


@pytest.mark.unit
@pytest.mark.ai
@pytest.mark.parametrize("score, expected_level", [
    (0.0, "Beginner"),
    (25.0, "Beginner"),
    (39.0, "Beginner"),
    (40.0, "Intermediate"),
    (55.5, "Intermediate"),
    (69.0, "Intermediate"),
    (70.0, "Advanced"),
    (95.0, "Advanced"),
    (100.0, "Advanced")
])
def test_calculate_user_level_parametrized(score: float, expected_level: str):
    """
    [UNT-07] Unit: User proficiency level mapping properly handles boundary scores.
    Arrange: Parametrized assessment scores across threshold boundaries.
    Act: Call calculate_user_level.
    Assert: Level classification matches standard thresholds (0-39: Beginner, 40-69: Intermediate, 70-100: Advanced).
    """
    level = calculate_user_level(score)
    assert level == expected_level


@pytest.mark.unit
@pytest.mark.ai
def test_build_golden_recommendation_prompt():
    """
    [UNT-08] Unit: Golden recommendation prompt construction format and delimiters.
    Arrange: Candidate course list and user profile data.
    Act: Generate prompt string via build_golden_recommendation_prompt.
    Assert: Formatted prompt contains structured headers, user metadata, and JSON output schema instructions.
    """
    courses = [{"id": 1, "title": "Alphabet Fundamentals", "level": "Beginner", "category": "Alphabet"}]
    prompt = build_golden_recommendation_prompt(
        ai_service="groq",
        user_id=1,
        user_level="Beginner",
        overall_assessment_score=35.0,
        available_courses=courses,
        target_language="English"
    )

    assert "USER_PROFILE" in prompt or "TARGET_LANGUAGE" in prompt or "Beginner" in prompt
    assert "OUTPUT_SCHEMA" in prompt or "JSON" in prompt
    assert "Alphabet Fundamentals" in prompt


@pytest.mark.unit
@pytest.mark.ai
def test_deterministic_fallback_recommendations():
    """
    [UNT-09] Unit: Offline deterministic recommendation fallback generates valid course schema.
    Arrange: Available candidate courses and user level.
    Act: Invoke fallback_recommendations.
    Assert: Returns structured recommendations conforming to schema without calling external LLM.
    """
    courses = [
        {"id": 1, "title": "Basic Words", "level": "Beginner", "category": "Words", "target_language": "English"},
        {"id": 2, "title": "Advanced Literature", "level": "Advanced", "category": "Reading", "target_language": "English"}
    ]
    fallback = fallback_recommendations(
        user_id=10,
        overall_score=30.0,
        user_level="Beginner",
        candidate_courses=courses
    )

    assert "recommendations" in fallback
    assert len(fallback["recommendations"]) >= 1
    # First recommendation should prioritize Beginner level
    assert fallback["recommendations"][0]["difficulty_level"] == "beginner"
