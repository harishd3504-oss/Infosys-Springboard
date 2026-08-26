"""
Comprehensive Pytest Test Suite for Robust Voice Analysis & Anti-Spoofing Pipeline.
Tests:
1. Audio decoding & feature extraction (WAV, PCM, WebM, base64)
2. Voice Activity Detection (VAD) (SPEECH, SILENCE, BACKGROUND_NOISE)
3. Voice Authenticity & Synthetic Speech / Anti-Spoofing Detection
4. Speech-to-text sentence normalization & phonetic Levenshtein alignment
5. Wrong sentence vs correct sentence detection (no 100% false positives)
6. Master Voice Analysis pipeline responses (HUMAN_SPEECH_VALIDATED, NO_SPEECH_DETECTED, SYNTHETIC_VOICE_DETECTED, AUDIO_TOO_SHORT)
7. FastAPI REST API endpoint (/api/voice) integration
"""
import base64
import math
import struct
import io
import wave
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal, Base, engine
from app.models.models import User, VoiceRecording
from app.auth import create_access_token
from app.services.voice.audio_service import audio_service
from app.services.voice.vad_service import vad_service
from app.services.voice.voice_authenticity_service import voice_authenticity_service
from app.services.voice.pronunciation_service import pronunciation_service
from app.services.voice.voice_analysis_service import voice_analysis_service

client = TestClient(app)


# ── Synthetic Audio Helper Generators ─────────────────────────────────────────

def generate_sine_wave_wav(duration: float = 2.0, freq: float = 200.0, sample_rate: int = 16000, amplitude: float = 0.3) -> bytes:
    """Generate synthetic pure tone WAV bytes."""
    n_samples = int(duration * sample_rate)
    samples = []
    for i in range(n_samples):
        val = amplitude * math.sin(2.0 * math.pi * freq * (i / sample_rate))
        samples.append(int(val * 32767.0))

    bio = io.BytesIO()
    with wave.open(bio, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f"<{n_samples}h", *samples))
    return bio.getvalue()


def generate_human_like_speech_wav(duration: float = 3.0, sample_rate: int = 16000) -> bytes:
    """Generate human-like speech WAV with pitch modulation, natural jitter, pauses, and formant variation."""
    n_samples = int(duration * sample_rate)
    samples = []
    for i in range(n_samples):
        t = i / sample_rate
        # Natural speech pitch modulation between 120Hz and 220Hz
        pitch_f0 = 150.0 + 35.0 * math.sin(2.0 * math.pi * 1.5 * t) + 10.0 * math.sin(2.0 * math.pi * 4.0 * t)
        # Formants (F1=600Hz, F2=1200Hz, F3=2400Hz)
        formant1 = 0.35 * math.sin(2.0 * math.pi * pitch_f0 * t)
        formant2 = 0.25 * math.sin(2.0 * math.pi * (pitch_f0 * 2.0) * t)
        formant3 = 0.15 * math.sin(2.0 * math.pi * (pitch_f0 * 3.5) * t)
        
        # Natural syllabic envelope with periodic breath pauses
        syllable_env = max(0.0, math.sin(2.0 * math.pi * 3.0 * t))
        val = (formant1 + formant2 + formant3) * syllable_env
        samples.append(int(val * 32767.0))

    bio = io.BytesIO()
    with wave.open(bio, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f"<{n_samples}h", *samples))
    return bio.getvalue()


def generate_silent_wav(duration: float = 2.0, sample_rate: int = 16000) -> bytes:
    """Generate silent WAV bytes with baseline microscopic noise."""
    n_samples = int(duration * sample_rate)
    samples = [0] * n_samples

    bio = io.BytesIO()
    with wave.open(bio, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f"<{n_samples}h", *samples))
    return bio.getvalue()


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def auth_header():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    user = session.query(User).first()
    if not user:
        user = User(
            full_name="Voice Test User",
            email="voice_tester@sahaayak.org",
            hashed_password="secure_password",
            learning_language="English",
            native_language="Hindi"
        )
        session.add(user)
        session.commit()
        session.refresh(user)
    token = create_access_token({"sub": str(user.id), "email": user.email, "role": "Learner"})
    session.close()
    return {"Authorization": f"Bearer {token}"}


# ── 1. Audio Decoding & Feature Extraction Tests ──────────────────────────────

def test_decode_audio_with_data_uri():
    raw = b"test_audio_payload"
    b64 = base64.b64encode(raw).decode("utf-8")
    with_header = f"data:audio/webm;base64,{b64}"
    
    decoded = audio_service.decode_audio(with_header)
    assert decoded == raw


def test_extract_audio_features_human_like():
    wav_bytes = generate_human_like_speech_wav(duration=2.5)
    features = audio_service.extract_audio_features(wav_bytes)

    assert features["byte_length"] > 1000
    assert features["duration_seconds"] >= 2.0
    assert features["rms_amplitude"] > 0.01
    assert features["is_silent"] is False
    assert features["audio_quality"] >= 0.40


def test_extract_audio_features_silence():
    silent_bytes = generate_silent_wav(duration=2.0)
    features = audio_service.extract_audio_features(silent_bytes)

    assert features["is_silent"] is True
    assert features["rms_amplitude"] < 0.01
    assert features["audio_quality"] <= 0.35


# ── 2. Voice Activity Detection (VAD) Tests ───────────────────────────────────

def test_vad_speech_detected():
    wav_bytes = generate_human_like_speech_wav(duration=3.0)
    features = audio_service.extract_audio_features(wav_bytes)
    vad = vad_service.detect_voice_activity(features)

    assert vad["speech_detected"] is True
    assert vad["vad_status"] in ("SPEECH", "MIXED")
    assert vad["speech_duration_seconds"] > 0.5
    assert vad["speech_ratio"] > 0.15


def test_vad_silence_classified():
    silent_bytes = generate_silent_wav(duration=2.5)
    features = audio_service.extract_audio_features(silent_bytes)
    vad = vad_service.detect_voice_activity(features)

    assert vad["speech_detected"] is False
    assert vad["vad_status"] == "SILENCE"
    assert vad["speech_duration_seconds"] == 0.0


# ── 3. Voice Authenticity & Anti-Spoofing Tests ───────────────────────────────

def test_authenticity_human_speech():
    wav_bytes = generate_human_like_speech_wav(duration=3.0)
    features = audio_service.extract_audio_features(wav_bytes)
    vad = vad_service.detect_voice_activity(features)
    auth = voice_authenticity_service.analyze_voice_authenticity(features, vad)

    assert auth["classification"] in ("human", "likely_human")
    assert auth["human_probability"] >= 0.60
    assert auth["synthetic_probability"] < 0.40
    assert auth["confidence"] > 0.40


def test_authenticity_synthetic_robotic_tone():
    # Constant frequency sine wave represents pure robotic / machine-generated synthetic tone
    sine_bytes = generate_sine_wave_wav(duration=3.0, freq=220.0, amplitude=0.4)
    features = audio_service.extract_audio_features(sine_bytes)
    vad = vad_service.detect_voice_activity(features)
    auth = voice_authenticity_service.analyze_voice_authenticity(features, vad)

    # Pure robotic tone has 0 pitch variance -> high synthetic probability
    assert auth["pitch_variability"] < 0.05
    assert auth["synthetic_probability"] >= 0.55


def test_authenticity_silence_returns_unknown():
    silent_bytes = generate_silent_wav(duration=2.0)
    features = audio_service.extract_audio_features(silent_bytes)
    vad = vad_service.detect_voice_activity(features)
    auth = voice_authenticity_service.analyze_voice_authenticity(features, vad)

    assert auth["classification"] == "unknown"
    assert auth["confidence"] == 0.0


# ── 4. Speech-to-Text & Pronunciation Comparison Tests ───────────────────────

def test_pronunciation_exact_match():
    target = "Namaste! Welcome to Sahaayak AI Literacy Platform."
    spoken = "Namaste Welcome to Sahaayak AI Literacy Platform"
    
    result = pronunciation_service.evaluate_pronunciation_and_content(target, spoken)
    assert result["status"] == "correct"
    assert result["word_accuracy"] == 100.0
    assert result["final_score"] >= 88.0
    assert len(result["missing_words"]) == 0


def test_pronunciation_minor_punctuation_differences():
    target = "Practice speaking clearly every day to improve confidence."
    spoken = "Practice, speaking clearly EVERY day to improve confidence!"
    
    result = pronunciation_service.evaluate_pronunciation_and_content(target, spoken)
    assert result["status"] == "correct"
    assert result["word_accuracy"] == 100.0
    assert result["final_score"] >= 88.0


def test_pronunciation_wrong_sentence_anti_false_positive():
    target = "Namaste! Welcome to Sahaayak AI Literacy Platform."
    spoken = "The weather is very hot and rainy outside today."
    
    result = pronunciation_service.evaluate_pronunciation_and_content(target, spoken)
    assert result["status"] == "wrong_reading"
    # Anti-false-positive: MUST NOT be high score or 100%!
    assert result["final_score"] < 35.0
    assert result["content_accuracy"] < 35.0
    assert len(result["missing_words"]) > 0


def test_pronunciation_partial_match():
    target = "The sun rises in the east and sets in the west."
    spoken = "The sun rises in the east."  # Missing second half
    
    result = pronunciation_service.evaluate_pronunciation_and_content(target, spoken)
    assert result["status"] == "partial"
    assert 30.0 <= result["final_score"] <= 80.0
    assert len(result["missing_words"]) > 0


def test_pronunciation_empty_speech():
    target = "Reading opens new doors."
    result = pronunciation_service.evaluate_pronunciation_and_content(target, "")
    assert result["status"] == "no_speech"
    assert result["final_score"] == 0.0


# ── 5. Master Voice Analysis Pipeline Tests ───────────────────────────────────

def test_pipeline_valid_human_speech():
    wav_bytes = generate_human_like_speech_wav(duration=3.0)
    b64 = base64.b64encode(wav_bytes).decode("utf-8")
    target = "Namaste! Welcome to Sahaayak AI Literacy Platform."
    
    result = voice_analysis_service.analyze_voice_recording(
        target_text=target,
        audio_base64=b64,
        transcription="Namaste Welcome to Sahaayak AI Literacy Platform",
        attempt_id="att_101",
        duration_seconds=3.0
    )

    assert result["status"] == "success"
    assert result["reason"] == "HUMAN_SPEECH_VALIDATED"
    assert result["attempt_id"] == "att_101"
    assert result["analysis"]["voice_authenticity"]["classification"] in ("human", "likely_human")
    assert result["analysis"]["speech_detection"]["speech_detected"] is True
    assert result["analysis"]["content_accuracy"]["word_accuracy"] == 100.0
    assert result["analysis"]["final_score"] >= 85.0


def test_pipeline_silence_detection():
    silent_bytes = generate_silent_wav(duration=2.5)
    b64 = base64.b64encode(silent_bytes).decode("utf-8")
    
    result = voice_analysis_service.analyze_voice_recording(
        target_text="Namaste Welcome to Sahaayak",
        audio_base64=b64,
        transcription="",
        attempt_id="att_silence"
    )

    assert result["status"] == "invalid"
    assert result["reason"] == "NO_SPEECH_DETECTED"
    assert result["attempt_id"] == "att_silence"
    assert result["analysis"]["speech_detection"]["speech_detected"] is False
    assert result["analysis"]["final_score"] == 0.0


def test_pipeline_too_short_audio():
    short_bytes = generate_human_like_speech_wav(duration=0.3)
    b64 = base64.b64encode(short_bytes).decode("utf-8")
    
    result = voice_analysis_service.analyze_voice_recording(
        target_text="Namaste Welcome",
        audio_base64=b64,
        transcription="",
        duration_seconds=0.3
    )

    assert result["status"] == "invalid"
    assert result["reason"] == "AUDIO_TOO_SHORT"


# ── 6. FastAPI REST API Endpoint Tests (/api/voice) ──────────────────────────

def test_api_voice_evaluation_human_success(auth_header):
    wav_bytes = generate_human_like_speech_wav(duration=3.0)
    b64 = base64.b64encode(wav_bytes).decode("utf-8")
    payload = {
        "target_text": "Practice speaking clearly every day to improve confidence.",
        "audio_base64": b64,
        "transcription": "Practice speaking clearly every day to improve confidence",
        "attempt_id": "api_att_123",
        "duration_seconds": 3.0
    }

    response = client.post("/api/voice", json=payload, headers=auth_header)
    assert response.status_code == 200
    data = response.json()

    assert data["target_text"] == payload["target_text"]
    assert data["attempt_id"] == "api_att_123"
    assert data["status"] == "success"
    assert data["reason"] == "HUMAN_SPEECH_VALIDATED"
    assert "analysis" in data
    assert data["overall_score"] >= 80.0


def test_api_voice_evaluation_missing_target(auth_header):
    payload = {
        "target_text": "",
        "audio_base64": "some_dummy_data"
    }
    response = client.post("/api/voice", json=payload, headers=auth_header)
    assert response.status_code == 400


def test_api_voice_evaluation_wrong_sentence(auth_header):
    wav_bytes = generate_human_like_speech_wav(duration=2.5)
    b64 = base64.b64encode(wav_bytes).decode("utf-8")
    payload = {
        "target_text": "Namaste! Welcome to Sahaayak AI Literacy Platform.",
        "audio_base64": b64,
        "transcription": "The weather is completely different today.",
        "attempt_id": "att_mismatch"
    }

    response = client.post("/api/voice", json=payload, headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    
    # Must report low accuracy and not 100%
    assert data["overall_score"] < 40.0
    assert data["accuracy_score"] < 40.0


# ── 7. Golden Prompt Multilingual & STT Spelling Tolerance Tests ─────────────
from app.services.voice.golden_pronunciation_prompt import build_golden_pronunciation_prompt, SUPPORTED_LANGUAGES_META

def test_golden_prompt_builder_all_ten_languages():
    """Verify Golden Prompt generates valid structured prompts for all 10 languages."""
    languages = [
        "English", "Tamil", "Hindi", "Telugu", "Kannada",
        "Malayalam", "Marathi", "Gujarati", "Bengali", "Punjabi"
    ]
    dummy_feats = {
        "duration_seconds": 2.5,
        "rms_amplitude": 0.08,
        "snr_db": 18.5,
        "audio_quality": 0.88,
        "is_silent": False
    }

    for lang in languages:
        prompt = build_golden_pronunciation_prompt(
            target_text="Namaste Welcome",
            transcript="Namaste Welcome",
            audio_features=dummy_feats,
            language=lang,
            user_level="Beginner",
            ai_service="groq"
        )
        assert "GOLDEN PROMPT — HUMAN PRONUNCIATION ANALYSIS" in prompt
        assert lang in prompt
        assert SUPPORTED_LANGUAGES_META[lang]["native_name"] in prompt
        assert "REQUIRED_JSON_SCHEMA" in prompt


def test_pronunciation_golden_rule_stt_spelling_mismatch_audio_correct():
    """
    CRITICAL GOLDEN RULE:
    When audio pronunciation is correct but STT spelling differs (e.g. 'compyuter' vs 'computer'),
    pronunciation MUST be marked as 'correct' and NOT penalized.
    """
    target = "computer"
    spoken_transcript = "compyuter"
    audio_feats = {"is_silent": False, "duration_seconds": 1.5, "audio_quality": 0.90}
    vad_data = {"speech_detected": True, "vad_status": "SPEECH"}

    result = pronunciation_service.evaluate_pronunciation_and_content(
        target_text=target,
        transcription=spoken_transcript,
        vad_results=vad_data,
        audio_features=audio_feats,
        language="English"
    )

    assert result["pronunciation"] == "correct"
    assert result["score"] >= 88
    assert result["stt_warning"] is not None
    assert "Transcript differs from the target" in result["stt_warning"]
    assert len(result["errors"]) == 0


def test_pronunciation_golden_rule_phoneme_substitution_detected():
    """
    When the audio contains an actual sound substitution (e.g. /θ/ -> /t/ in 'three'),
    the system must detect phoneme substitution error.
    """
    target = "three"
    spoken_transcript = "tree"
    audio_feats = {"is_silent": False, "duration_seconds": 1.2, "audio_quality": 0.88}
    vad_data = {"speech_detected": True, "vad_status": "SPEECH"}

    result = pronunciation_service.evaluate_pronunciation_and_content(
        target_text=target,
        transcription=spoken_transcript,
        vad_results=vad_data,
        audio_features=audio_feats,
        language="English"
    )

    assert result["pronunciation"] == "incorrect"
    assert len(result["errors"]) > 0
    assert result["errors"][0]["type"] == "phoneme_substitution"
    assert result["errors"][0]["expected"] == "θ"
    assert result["errors"][0]["detected"] == "t"


def test_pronunciation_indic_languages():
    """Verify pronunciation engine evaluation on native Indic scripts."""
    indic_cases = [
        ("Tamil", "வணக்கம்", "வணக்கம்"),
        ("Hindi", "नमस्ते", "नमस्ते"),
        ("Telugu", "నమస్తే", "నమస్తే"),
        ("Kannada", "ನಮಸ್ಕಾರ", "ನಮಸ್ಕಾರ"),
        ("Malayalam", "നമസ്കാരം", "നമസ്കാരം"),
        ("Punjabi", "ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ", "ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ"),
        ("Bengali", "নমস্কার", "নমস্কার")
    ]

    audio_feats = {"is_silent": False, "duration_seconds": 2.0, "audio_quality": 0.90}
    vad_data = {"speech_detected": True, "vad_status": "SPEECH"}

    for lang, target, transcript in indic_cases:
        result = pronunciation_service.evaluate_pronunciation_and_content(
            target_text=target,
            transcription=transcript,
            vad_results=vad_data,
            audio_features=audio_feats,
            language=lang
        )
        assert result["pronunciation"] == "correct"
        assert result["score"] >= 85

