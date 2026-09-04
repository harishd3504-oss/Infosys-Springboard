import pytest
from app.services.voice.pronunciation_service import pronunciation_service

TARGET = "Namaste! Welcome to Sahaayak AI Literacy Platform."

def test_case_1_exact_match():
    spoken = "Namaste Welcome to Sahaayak AI Literacy Platform"
    res = pronunciation_service.evaluate_pronunciation_and_content(TARGET, spoken)
    assert res["content_accuracy"] == 100.0
    assert res["final_score"] == 100.0
    assert res["missing_words"] == []
    assert res["extra_words"] == []
    assert res["status"] == "correct"

def test_case_2_unrelated_speech():
    spoken = "Good morning everyone"
    res = pronunciation_service.evaluate_pronunciation_and_content(TARGET, spoken)
    assert res["content_accuracy"] == 0.0
    assert res["final_score"] == 0.0
    assert res["status"] == "wrong_reading"
    assert len(res["missing_words"]) > 0

def test_case_3_partial_sentence():
    spoken = "Namaste Welcome to Sahaayak"
    res = pronunciation_service.evaluate_pronunciation_and_content(TARGET, spoken)
    assert 40.0 <= res["content_accuracy"] <= 65.0
    assert 40.0 <= res["final_score"] <= 65.0
    assert "AI" in res["missing_words"]
    assert "Literacy" in res["missing_words"]
    assert "Platform." in res["missing_words"]

def test_case_4_near_match_one_missing():
    spoken = "Namaste Welcome to Sahaayak AI Platform"
    res = pronunciation_service.evaluate_pronunciation_and_content(TARGET, spoken)
    assert 75.0 <= res["content_accuracy"] < 100.0
    assert 75.0 <= res["final_score"] < 100.0
    assert res["missing_words"] == ["Literacy"]

def test_case_5_empty_speech():
    spoken = ""
    res = pronunciation_service.evaluate_pronunciation_and_content(TARGET, spoken)
    assert res["content_accuracy"] == 0.0
    assert res["final_score"] == 0.0
    assert res["status"] == "no_speech"
    assert len(res["missing_words"]) > 0

def test_case_6_reversed_word_order():
    spoken = "Platform Literacy AI Sahaayak to Welcome Namaste"
    res = pronunciation_service.evaluate_pronunciation_and_content(TARGET, spoken)
    # Reversed order must be significantly lower than 100%
    assert res["content_accuracy"] <= 35.0
    assert res["final_score"] <= 35.0
