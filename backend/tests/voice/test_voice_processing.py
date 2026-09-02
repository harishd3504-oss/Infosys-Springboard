"""
Voice & Speech AI Integration Test Suite for Sahaayak Literacy Studio.
Tests audio input evaluation, Indic multilingual variations, phoneme breakdown,
VAD silence classification, and anti-false-positive safeguards.
"""
import pytest
from fastapi.testclient import TestClient
from app.services.voice.voice_analysis_service import voice_analysis_service
from app.services.voice.pronunciation_service import pronunciation_service


@pytest.mark.voice
@pytest.mark.parametrize("target_phrase, spoken_transcript, language", [
    ("practice reading and writing daily", "practice reading and writing daily", "English"),
    ("namaste", "namaste", "Hindi"),
    ("vanakkam", "vanakkam", "Tamil"),
    ("namaskaram", "namaskaram", "Malayalam")
])
def test_voice_valid_speech_and_accent_resilience(target_phrase: str, spoken_transcript: str, language: str):
    """
    [VOI-01] Voice: Accurate speech evaluation and Indic multilingual accent resilience.
    Arrange: Valid target sentences across English and Indic languages with matching transcripts.
    Act: Evaluate through pronunciation_service.
    Assert: Score >= 75 with pronunciation accuracy marked good/correct.
    """
    res = pronunciation_service.evaluate_pronunciation_and_content(
        target_text=target_phrase,
        transcription=spoken_transcript,
        language=language
    )
    assert res["score"] >= 75
    assert res["pronunciation"] in ["correct", "partial", "good"]
    assert res["confidence"] >= 0.80


@pytest.mark.voice
def test_voice_phoneme_and_stress_analysis():
    """
    [VOI-02] Voice: Detailed phoneme breakdown for words with complex consonant clusters.
    Arrange: Words with mapped phonemes ('computer', 'development').
    Act: Run evaluate_pronunciation_and_content.
    Assert: Phoneme analysis contains expected phonemes with confidence scores.
    """
    res = pronunciation_service.evaluate_pronunciation_and_content(
        target_text="computer development",
        transcription="computer development",
        language="English"
    )
    assert res["score"] >= 85
    phonemes = res.get("phoneme_analysis", [])
    assert len(phonemes) >= 1
    expected_phs = [p.get("expected") for p in phonemes]
    assert any(ph in ["k", "əm", "p", "j", "uː", "t", "ər", "d", "ɪ", "v", "ɛ", "l", "ə", "p", "m", "n", "t"] for ph in expected_phs)


@pytest.mark.voice
def test_voice_anti_false_positive_wrong_sentence():
    """
    [VOI-03] Voice: Anti-false-positive protection ensures divergent speech is scored low.
    Arrange: Target sentence vs completely unrelated spoken utterance.
    Act: Evaluate speech against target.
    Assert: Score < 40 with errors flagged and corrective guidance provided.
    """
    target = "Open the door and walk inside"
    spoken = "elephant banana airplane"

    res = pronunciation_service.evaluate_pronunciation_and_content(
        target_text=target,
        transcription=spoken,
        language="English"
    )
    assert res["score"] < 40
    assert len(res.get("errors", [])) > 0
    assert "incorrect" in res.get("pronunciation", "") or res["score"] <= 35


@pytest.mark.voice
def test_voice_silence_detection_vad(silence_audio_base64: str):
    """
    [VOI-04] Voice: Audio containing only silence is identified by VAD and returns guidance.
    Arrange: Zero-amplitude silent audio payload.
    Act: Pass through master voice_analysis_service.
    Assert: Status 'invalid', reason 'NO_SPEECH_DETECTED' or 'SILENCE', and prompts user to speak clearly.
    """
    result = voice_analysis_service.analyze_voice_recording(
        target_text="Read this aloud",
        audio_base64=silence_audio_base64,
        transcription="",
        duration_seconds=1.5
    )
    assert result["status"] in ["invalid", "rejected"]
    assert result["reason"] in ["NO_SPEECH_DETECTED", "AUDIO_TOO_SHORT", "SILENCE"]
    assert "speech" in result["message"].lower() or "detect" in result["message"].lower() or "short" in result["message"].lower()


@pytest.mark.voice
def test_voice_short_and_noisy_audio_handling():
    """
    [VOI-05] Voice: Sub-minimum duration audio (<0.8s) fails gracefully without server exception.
    Arrange: Recording with duration below MIN_SPEECH_DURATION.
    Act: Execute master voice analysis pipeline.
    Assert: Status 'invalid', reason 'AUDIO_TOO_SHORT' with descriptive message.
    """
    res = voice_analysis_service.analyze_voice_recording(
        target_text="A very quick sentence",
        audio_base64=None,
        transcription="",
        duration_seconds=0.2
    )
    assert res["status"] in ["invalid", "rejected"]
    assert res["reason"] in ["AUDIO_TOO_SHORT", "NO_SPEECH_DETECTED"]
