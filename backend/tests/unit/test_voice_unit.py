"""
Unit Test Suite for Voice Decoding, VAD, and Phonetic Normalization Services.
"""
import pytest
from app.services.voice.audio_service import audio_service
from app.services.voice.vad_service import vad_service
from app.services.voice.pronunciation_service import pronunciation_service


@pytest.mark.unit
@pytest.mark.voice
def test_audio_decoding_valid_and_corrupted(valid_audio_base64: str):
    """
    [UNT-04] Unit: Audio decoding handles clean base64, data URIs, and malformed inputs.
    Arrange: Valid base64, data URI prefixed base64, and corrupted strings.
    Act: Invoke audio_service.decode_audio.
    Assert: Valid base64 returns raw bytes starting with 'RIFF', corrupted returns empty bytes.
    """
    # Plain base64
    raw_bytes = audio_service.decode_audio(valid_audio_base64)
    assert len(raw_bytes) > 0
    assert raw_bytes.startswith(b'RIFF')

    # Data URI prefix
    data_uri = f"data:audio/wav;base64,{valid_audio_base64}"
    raw_uri_bytes = audio_service.decode_audio(data_uri)
    assert raw_uri_bytes.startswith(b'RIFF')

    # Invalid / empty base64
    empty_bytes = audio_service.decode_audio("")
    assert empty_bytes == b""

    none_bytes = audio_service.decode_audio(None)
    assert none_bytes == b""


@pytest.mark.unit
@pytest.mark.voice
def test_vad_frame_classification(silence_audio_base64: str):
    """
    [UNT-05] Unit: VAD accurately detects pure silence audio frames.
    Arrange: Audio features extracted from silent audio payload.
    Act: Run vad_service.detect_voice_activity.
    Assert: Silence audio returns vad_status 'SILENCE' and speech_detected False.
    """
    silent_bytes = audio_service.decode_audio(silence_audio_base64)
    silent_features = audio_service.extract_audio_features(silent_bytes, reported_duration=1.5)
    silent_vad = vad_service.detect_voice_activity(silent_features)

    assert silent_vad.get("speech_detected") is False
    assert silent_vad.get("vad_status") == "SILENCE"
    assert silent_vad.get("silence_ratio") == 1.0


@pytest.mark.unit
@pytest.mark.voice
@pytest.mark.parametrize("word1, word2, expected_match", [
    ("sahaayak", "sahayak", True),
    ("namaste", "namaste", True),
    ("computer", "computor", True),
    ("practice", "practice", True),
    ("reading", "swimming", False),
    ("apple", "banana", False)
])
def test_phonetic_normalization_and_similarity(word1: str, word2: str, expected_match: bool):
    """
    [UNT-06] Unit: Phonetic word similarity handles slight pronunciation spellings.
    Arrange: Parametrized pairs of matching phonetic variants and completely dissimilar words.
    Act: Call pronunciation_service.are_words_similar.
    Assert: Expected Boolean match result matches phonetic similarity.
    """
    assert pronunciation_service.are_words_similar(word1, word2) is expected_match
