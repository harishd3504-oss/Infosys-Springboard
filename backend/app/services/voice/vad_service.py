"""
Voice Activity Detection (VAD) Service.
Classifies audio frames into SPEECH, SILENCE, BACKGROUND_NOISE, and MIXED.
"""
import math
from typing import Dict, Any, List, Tuple
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class VADService:
    """Voice Activity Detector evaluating acoustic frame energy, zero crossings, and speech proportions."""

    def detect_voice_activity(self, audio_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze audio samples frame-by-frame (25ms windows) to detect speech presence,
        speech duration, and classify VAD status (SPEECH, SILENCE, BACKGROUND_NOISE, MIXED).
        """
        samples: List[float] = audio_features.get("samples", [])
        sample_rate: int = audio_features.get("sample_rate", 16000)
        total_duration: float = audio_features.get("duration_seconds", 0.0)
        rms: float = audio_features.get("rms_amplitude", 0.0)
        snr_db: float = audio_features.get("snr_db", 0.0)

        if not samples or len(samples) < int(sample_rate * 0.2) or audio_features.get("is_silent"):
            return {
                "vad_status": "SILENCE",
                "speech_detected": False,
                "speech_duration_seconds": 0.0,
                "speech_ratio": 0.0,
                "silence_ratio": 1.0,
                "speech_frames_count": 0,
                "total_frames_count": 0,
                "mean_speech_energy": 0.0,
                "audio_quality": 0.0
            }

        frame_len = int(sample_rate * 0.025)  # 25ms frame
        hop_len = int(sample_rate * 0.010)    # 10ms hop
        if frame_len <= 0 or hop_len <= 0:
            frame_len, hop_len = 400, 160

        n_samples = len(samples)
        frames_energy: List[float] = []
        frames_zcr: List[float] = []

        for start in range(0, n_samples - frame_len + 1, hop_len):
            chunk = samples[start:start + frame_len]
            # Frame RMS energy
            frame_energy = math.sqrt(sum(x * x for x in chunk) / frame_len)
            frames_energy.append(frame_energy)

            # Frame Zero-crossing rate
            zcr_c = sum(1 for i in range(1, len(chunk)) if (chunk[i] >= 0 and chunk[i-1] < 0) or (chunk[i] < 0 and chunk[i-1] >= 0))
            frames_zcr.append(zcr_c / float(frame_len))

        if not frames_energy:
            return {
                "vad_status": "SILENCE",
                "speech_detected": False,
                "speech_duration_seconds": 0.0,
                "speech_ratio": 0.0,
                "silence_ratio": 1.0,
                "speech_frames_count": 0,
                "total_frames_count": 0,
                "mean_speech_energy": 0.0,
                "audio_quality": 0.0
            }

        total_frames = len(frames_energy)
        sorted_energies = sorted(frames_energy)

        # Estimate adaptive energy threshold based on noise floor
        noise_frames_count = max(1, int(total_frames * 0.20))
        noise_floor = sum(sorted_energies[:noise_frames_count]) / noise_frames_count
        
        # Adaptive threshold for speech vs noise
        speech_energy_thresh = max(0.015, noise_floor * 2.5, rms * 0.40)

        speech_frames = 0
        speech_energy_sum = 0.0

        for idx, energy in enumerate(frames_energy):
            zcr = frames_zcr[idx]
            # Human speech frame: energy above threshold and typical vocal tract ZCR (between 0.02 and 0.45)
            if energy >= speech_energy_thresh and 0.02 <= zcr <= 0.48:
                speech_frames += 1
                speech_energy_sum += energy

        speech_ratio = speech_frames / float(total_frames) if total_frames > 0 else 0.0
        silence_ratio = max(0.0, 1.0 - speech_ratio)
        speech_duration = round(total_duration * speech_ratio, 2)
        mean_speech_energy = (speech_energy_sum / speech_frames) if speech_frames > 0 else 0.0

        # Determine VAD Classification Status
        if speech_ratio < 0.08 or speech_duration < 0.3 or rms < 0.009:
            vad_status = "SILENCE"
            speech_detected = False
        elif speech_ratio < 0.22 and snr_db < 6.0:
            vad_status = "BACKGROUND_NOISE"
            speech_detected = False
        elif speech_ratio >= 0.25 and snr_db >= 8.0:
            vad_status = "SPEECH"
            speech_detected = True
        else:
            vad_status = "MIXED"
            # If speech duration is sufficient, treat as speech with lower quality
            speech_detected = speech_duration >= settings.MIN_SPEECH_DURATION

        # Quality estimation based on SNR and speech ratio
        audio_quality = min(1.0, max(0.1, (snr_db / 25.0) * 0.6 + speech_ratio * 0.4))
        if not speech_detected:
            audio_quality = round(min(audio_quality, 0.35), 2)
        else:
            audio_quality = round(audio_quality, 2)

        return {
            "vad_status": vad_status,
            "speech_detected": speech_detected,
            "speech_duration_seconds": speech_duration,
            "speech_ratio": round(speech_ratio, 3),
            "silence_ratio": round(silence_ratio, 3),
            "speech_frames_count": speech_frames,
            "total_frames_count": total_frames,
            "mean_speech_energy": round(mean_speech_energy, 4),
            "audio_quality": audio_quality
        }


vad_service = VADService()
