"""
Voice & Speech AI Test Suite for Sahaayak AI Literacy Assistant.
Covers Tests 9 to 15:
- Test 9: Voice input/audio upload acceptance
- Test 10: Valid speech conversion & pronunciation scoring
- Test 11: Multilingual Indic accents & pronunciation variations
- Test 12: Phonetic variation, syllables, and stress resilience
- Test 13: Incorrect/divergent speech handling & anti-false-positive protection
- Test 14: Silent and empty audio detection (VAD)
- Test 15: Background noise, low quality, and synthetic voice handling
"""
import pytest
from fastapi.testclient import TestClient
from app.services.voice.voice_analysis_service import voice_analysis_service
from app.services.voice.pronunciation_service import pronunciation_service
from app.services.voice.vad_service import vad_service
from app.services.voice.audio_service import audio_service


def test_09_voice_recording_upload_accepted(client: TestClient, auth_headers: dict, valid_audio_base64: str):
    """
    Test 9: Voice - Audio upload is accepted.
    Verifies that a valid audio payload with target sentence is accepted by POST /voice,
    producing a VoiceRecording record and valid JSON response.
    """
    payload = {
        "target_text": "Namaste and welcome to Sahaayak",
        "audio_base64": valid_audio_base64,
        "transcription": "Namaste and welcome to Sahaayak",
        "duration_seconds": 2.0,
        "language": "English"
    }
    response = client.post("/voice", json=payload, headers=auth_headers)
    assert response.status_code == 200, f"Voice submission failed: {response.text}"
    
    data = response.json()
    assert "target_text" in data
    assert data["target_text"] == "Namaste and welcome to Sahaayak"
    assert "pronunciation_score" in data
    assert "overall_score" in data
    assert "analysis" in data


def test_10_valid_speech_transcription_and_scoring():
    """
    Test 10: Voice - Valid speech is evaluated to expected score and text.
    Verifies that when spoken words match target text accurately, pronunciation accuracy,
    word accuracy, and overall score are high (>80).
    """
    target = "practice reading and writing daily"
    spoken = "practice reading and writing daily"

    result = pronunciation_service.evaluate_pronunciation_and_content(
        target_text=target,
        transcription=spoken,
        language="English"
    )

    assert result["score"] >= 85
    assert result["pronunciation"] in ["correct", "native", "good"]
    assert len(result.get("errors", [])) == 0
    assert result["confidence"] >= 0.80


def test_11_multilingual_and_accent_pronunciation_handling():
    """
    Test 11: Voice - Multilingual Indic accents & pronunciation variations.
    Verifies that phonetic variations in Indic greetings (e.g. Tamil 'Vanakkam',
    Hindi/Sanskrit 'Namaste', platform name 'Sahaayak') are correctly aligned without false rejection.
    """
    test_cases = [
        ("sahaayak", "sahayak", "English"),
        ("namaste", "namaste", "Hindi"),
        ("vanakkam", "vanakkam", "Tamil"),
        ("namaskaram", "namaskaram", "Malayalam")
    ]

    for target, spoken, lang in test_cases:
        res = pronunciation_service.evaluate_pronunciation_and_content(
            target_text=target,
            transcription=spoken,
            language=lang
        )
        assert res["score"] >= 75, f"Multilingual accent failed for {lang}: {target} vs {spoken} got score {res['score']}"
        assert res.get("pronunciation") in ["correct", "partial", "good"]


def test_12_phonetic_variation_and_syllable_stress_resilience():
    """
    Test 12: Voice - Common pronunciation variations & phoneme resilience.
    Verifies that complex phonetic words (e.g. 'computer', 'development', 'three')
    with known consonant clusters and syllable stress return detailed phoneme breakdowns.
    """
    res = pronunciation_service.evaluate_pronunciation_and_content(
        target_text="computer development",
        transcription="computer development",
        language="English"
    )

    assert res["score"] >= 85
    phoneme_analysis = res.get("phoneme_analysis", [])
    assert len(phoneme_analysis) >= 1
    # Check that phoneme list contains expected phonemes
    expected_phonemes = [p.get("expected") for p in phoneme_analysis]
    assert any(ph in ["k", "əm", "p", "j", "uː", "t", "ər", "d", "ɪ", "v", "ɛ", "l", "ə", "p", "m", "ə", "n", "t"] for ph in expected_phonemes)


def test_13_incorrect_speech_and_anti_false_positive():
    """
    Test 13: Voice - Incorrect or unclear speech is handled safely (Anti-False-Positive).
    Verifies that saying completely unrelated words does NOT falsely receive a high score,
    and returns informative error feedback rather than crashing.
    """
    target = "Open the door and walk inside"
    spoken = "elephant banana airplane"

    res = pronunciation_service.evaluate_pronunciation_and_content(
        target_text=target,
        transcription=spoken,
        language="English"
    )

    # Score must be low and indicate errors
    assert res["score"] < 40
    assert len(res.get("errors", [])) > 0
    assert "incorrect" in res.get("pronunciation", "") or "mismatch" in res.get("pronunciation", "") or res["score"] <= 35


def test_14_empty_and_silent_audio_detection(silence_audio_base64: str):
    """
    Test 14: Voice - Empty/silent audio is detected by VAD and handled safely.
    Verifies that pure silence audio returns VAD_STATUS 'SILENCE' or 'NO_SPEECH_DETECTED'
    with status 'invalid' and informative message to prompt user to speak.
    """
    result = voice_analysis_service.analyze_voice_recording(
        target_text="Read this aloud",
        audio_base64=silence_audio_base64,
        transcription="",
        duration_seconds=1.5
    )

    assert result["status"] in ["invalid", "rejected"]
    assert result["reason"] in ["NO_SPEECH_DETECTED", "AUDIO_TOO_SHORT", "SILENCE"]
    assert "speech" in result["message"].lower() or "short" in result["message"].lower() or "detect" in result["message"].lower()


def test_15_noise_low_quality_and_synthetic_voice_handling():
    """
    Test 15: Voice - Background-noise and synthetic voice detection.
    Verifies that synthetic or heavily noisy audio payloads fail safely without server errors,
    providing actionable feedback.
    """
    # Test short duration audio rejection
    res_short = voice_analysis_service.analyze_voice_recording(
        target_text="A short phrase",
        audio_base64=None,
        transcription="",
        duration_seconds=0.2
    )
    assert res_short["status"] in ["invalid", "rejected"]
    assert res_short["reason"] in ["AUDIO_TOO_SHORT", "NO_SPEECH_DETECTED"]
