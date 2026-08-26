"""
Voice Processing Package for Sahaayak AI Platform.
Provides Audio Decoding, VAD, Anti-Spoofing Authenticity, and Pronunciation Alignment.
"""
from app.services.voice.audio_service import audio_service
from app.services.voice.vad_service import vad_service
from app.services.voice.voice_authenticity_service import voice_authenticity_service
from app.services.voice.pronunciation_service import pronunciation_service
from app.services.voice.voice_analysis_service import voice_analysis_service

__all__ = [
    "audio_service",
    "vad_service",
    "voice_authenticity_service",
    "pronunciation_service",
    "voice_analysis_service"
]
