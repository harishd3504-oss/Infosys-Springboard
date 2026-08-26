"""
Master Voice Analysis Service.
Coordinates Audio Decoding, VAD, Anti-Spoofing Authenticity, ASR, and Pronunciation Alignment.
"""
import uuid
from typing import Dict, Any, Optional
import logging

from app.config import settings
from app.services.voice.audio_service import audio_service
from app.services.voice.vad_service import vad_service
from app.services.voice.voice_authenticity_service import voice_authenticity_service
from app.services.voice.pronunciation_service import pronunciation_service

logger = logging.getLogger(__name__)


class VoiceAnalysisService:
    """Master pipeline orchestrator for audio analysis and voice verification."""

    def analyze_voice_recording(
        self,
        target_text: str,
        audio_base64: Optional[str] = None,
        transcription: Optional[str] = None,
        attempt_id: Optional[str] = None,
        duration_seconds: Optional[float] = None,
        language: str = "English"
    ) -> Dict[str, Any]:
        """
        Execute full two-stage voice analysis pipeline:
        1. Audio Validation & VAD
        2. Acoustic Voice Authenticity (Human vs Synthetic)
        3. ASR & Content Accuracy / Pronunciation Scoring
        """
        current_attempt_id = attempt_id or str(uuid.uuid4())

        # 1. Decode audio bytes
        audio_bytes = audio_service.decode_audio(audio_base64) if audio_base64 else b""

        # 2. Extract acoustic features
        audio_features = audio_service.extract_audio_features(
            audio_bytes=audio_bytes,
            reported_duration=duration_seconds
        )

        duration = audio_features.get("duration_seconds", 0.0)

        # 3. Check for empty / too short audio
        if not audio_bytes or (duration < settings.MIN_SPEECH_DURATION and not transcription):
            return {
                "status": "invalid",
                "reason": "AUDIO_TOO_SHORT",
                "message": f"Recording duration ({duration:.1f}s) is too short. Minimum duration is {settings.MIN_SPEECH_DURATION}s.",
                "attempt_id": current_attempt_id,
                "analysis": {
                    "voice_authenticity": {
                        "classification": "unknown",
                        "human_probability": 0.0,
                        "synthetic_probability": 0.0,
                        "confidence": 0.0
                    },
                    "speech_detection": {
                        "speech_detected": False,
                        "speech_duration_seconds": duration,
                        "audio_quality": 0.0,
                        "vad_status": "SILENCE"
                    },
                    "transcription": {
                        "text": "",
                        "confidence": 0.0
                    },
                    "content_accuracy": {
                        "score": 0.0,
                        "word_accuracy": 0.0,
                        "missing_words": target_text.split(),
                        "extra_words": [],
                        "incorrect_words": []
                    },
                    "speech_score": {
                        "overall": 0.0,
                        "word_accuracy": 0.0,
                        "pronunciation_accuracy": 0.0,
                        "fluency": 0.0
                    },
                    "final_score": 0.0
                }
            }

        # 4. Voice Activity Detection (VAD)
        vad_results = vad_service.detect_voice_activity(audio_features)

        # If pure silence or no voice detected
        if vad_results.get("vad_status") == "SILENCE" or (not vad_results.get("speech_detected") and not transcription):
            return {
                "status": "invalid",
                "reason": "NO_SPEECH_DETECTED",
                "message": "No clear human speech was detected. Please speak clearly into your microphone.",
                "attempt_id": current_attempt_id,
                "analysis": {
                    "voice_authenticity": {
                        "classification": "unknown",
                        "human_probability": 0.0,
                        "synthetic_probability": 0.0,
                        "confidence": 0.0
                    },
                    "speech_detection": vad_results,
                    "transcription": {
                        "text": "",
                        "confidence": 0.0
                    },
                    "content_accuracy": {
                        "score": 0.0,
                        "word_accuracy": 0.0,
                        "missing_words": target_text.split(),
                        "extra_words": [],
                        "incorrect_words": []
                    },
                    "speech_score": {
                        "overall": 0.0,
                        "word_accuracy": 0.0,
                        "pronunciation_accuracy": 0.0,
                        "fluency": 0.0
                    },
                    "final_score": 0.0
                }
            }

        # Check for poor audio quality / excessive background noise
        if vad_results.get("vad_status") == "BACKGROUND_NOISE" and vad_results.get("audio_quality", 0.0) < settings.MIN_AUDIO_QUALITY:
            return {
                "status": "invalid",
                "reason": "AUDIO_QUALITY_TOO_LOW",
                "message": "Background noise level is too high for accurate evaluation. Please record in a quieter environment.",
                "attempt_id": current_attempt_id,
                "analysis": {
                    "voice_authenticity": {
                        "classification": "unknown",
                        "human_probability": 0.0,
                        "synthetic_probability": 0.0,
                        "confidence": 0.0
                    },
                    "speech_detection": vad_results,
                    "transcription": {
                        "text": transcription or "",
                        "confidence": 0.30
                    },
                    "content_accuracy": {
                        "score": 0.0,
                        "word_accuracy": 0.0,
                        "missing_words": target_text.split(),
                        "extra_words": [],
                        "incorrect_words": []
                    },
                    "speech_score": {
                        "overall": 0.0,
                        "word_accuracy": 0.0,
                        "pronunciation_accuracy": 0.0,
                        "fluency": 0.0
                    },
                    "final_score": 0.0
                }
            }

        # 5. Voice Authenticity & Synthetic Speech / Anti-Spoofing Analysis
        authenticity_results = voice_authenticity_service.analyze_voice_authenticity(
            audio_features=audio_features,
            vad_results=vad_results
        )

        classification = authenticity_results.get("classification")
        synth_prob = authenticity_results.get("synthetic_probability", 0.0)
        auth_confidence = authenticity_results.get("confidence", 0.0)

        # Reject if high confidence synthetic voice detected
        if (classification in ("synthetic", "likely_synthetic") and synth_prob >= settings.VOICE_SYNTHETIC_THRESHOLD and auth_confidence >= 0.70):
            return {
                "status": "rejected",
                "reason": "SYNTHETIC_VOICE_DETECTED",
                "message": "Please use your natural voice and speak directly into the microphone.",
                "attempt_id": current_attempt_id,
                "analysis": {
                    "voice_authenticity": authenticity_results,
                    "speech_detection": vad_results,
                    "transcription": {
                        "text": transcription or "",
                        "confidence": 0.50
                    },
                    "content_accuracy": {
                        "score": 0.0,
                        "word_accuracy": 0.0,
                        "missing_words": target_text.split(),
                        "extra_words": [],
                        "incorrect_words": []
                    },
                    "speech_score": {
                        "overall": 0.0,
                        "word_accuracy": 0.0,
                        "pronunciation_accuracy": 0.0,
                        "fluency": 0.0
                    },
                    "final_score": 0.0
                }
            }

        # 6. Speech-to-Text & Pronunciation Comparison (Golden Prompt Engine)
        spoken_text = transcription or ""
        pron_results = pronunciation_service.evaluate_pronunciation_and_content(
            target_text=target_text,
            transcription=spoken_text,
            vad_results=vad_results,
            audio_features=audio_features,
            language=language
        )

        # Determine overall pipeline status
        if auth_confidence < 0.35:
            pipeline_status = "needs_retry"
            pipeline_reason = "VOICE_AUTHENTICITY_UNCERTAIN"
            pipeline_message = "Voice authenticity confidence is low. Please speak in a natural tone."
        else:
            pipeline_status = "success"
            pipeline_reason = "HUMAN_SPEECH_VALIDATED"
            pipeline_message = pron_results.get("feedback")

        final_score = pron_results.get("final_score", 0.0)

        structured_response = {
            "status": pipeline_status,
            "reason": pipeline_reason,
            "message": pipeline_message,
            "attempt_id": current_attempt_id,
            "target": target_text,
            "transcript": spoken_text,
            "voice_type": authenticity_results.get("classification", "human"),
            "audio_quality": "good" if duration >= 1.0 else "moderate",
            "pronunciation": pron_results.get("pronunciation", "correct" if final_score >= 85 else "partial"),
            "score": int(final_score),
            "confidence": pron_results.get("confidence", 0.92),
            "phoneme_analysis": pron_results.get("phoneme_analysis", []),
            "errors": pron_results.get("errors", []),
            "feedback": pipeline_message,
            "stt_warning": pron_results.get("stt_warning"),
            "analysis": {
                "voice_authenticity": authenticity_results,
                "speech_detection": vad_results,
                "transcription": {
                    "text": pron_results.get("transcribed_text", spoken_text),
                    "confidence": pron_results.get("transcription_confidence", 0.85)
                },
                "content_accuracy": {
                    "score": pron_results.get("content_accuracy", 0.0),
                    "word_accuracy": pron_results.get("word_accuracy", 0.0),
                    "missing_words": pron_results.get("missing_words", []),
                    "extra_words": pron_results.get("extra_words", []),
                    "incorrect_words": pron_results.get("incorrect_words", [])
                },
                "speech_score": {
                    "overall": final_score,
                    "word_accuracy": pron_results.get("word_accuracy", 0.0),
                    "pronunciation_accuracy": pron_results.get("pronunciation_accuracy", 0.0),
                    "fluency": pron_results.get("fluency", 0.0)
                },
                "phoneme_analysis": pron_results.get("phoneme_analysis", []),
                "errors": pron_results.get("errors", []),
                "stt_warning": pron_results.get("stt_warning"),
                "final_score": final_score
            }
        }

        return structured_response


voice_analysis_service = VoiceAnalysisService()
