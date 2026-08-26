"""
Audio Processing Service.
Handles audio decoding, sample normalization, signal metrics, energy, SNR, and quality evaluation.
"""
import base64
import io
import math
import struct
import wave
import re
from typing import Dict, Any, Optional, List, Tuple
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class AudioService:
    """Service for decoding audio payloads and extracting core acoustic signal features."""

    def decode_audio(self, audio_base64: str) -> bytes:
        """
        Decode base64 audio string, automatically stripping any Data URI header (e.g. data:audio/webm;base64,).
        """
        if not audio_base64:
            return b""

        cleaned = audio_base64.strip()
        if "," in cleaned and cleaned.startswith("data:"):
            cleaned = cleaned.split(",", 1)[1]

        try:
            return base64.b64decode(cleaned)
        except Exception as e:
            logger.warning(f"Error decoding base64 audio payload: {e}")
            return b""

    def parse_samples(self, audio_bytes: bytes) -> Tuple[List[float], int]:
        """
        Parse raw audio bytes into normalized float samples [-1.0, 1.0] and sample rate.
        Supports WAV headers directly and falls back to 16-bit / 8-bit PCM byte decoding for WebM/raw containers.
        """
        if not audio_bytes or len(audio_bytes) < 16:
            return [], 16000

        # Try standard WAV header
        try:
            with io.BytesIO(audio_bytes) as bio:
                with wave.open(bio, "rb") as wf:
                    n_channels = wf.getnchannels()
                    sampwidth = wf.getsampwidth()
                    framerate = wf.getframerate()
                    n_frames = wf.getnframes()
                    raw_frames = wf.readframes(n_frames)

                    samples = []
                    if sampwidth == 2:  # 16-bit PCM
                        fmt = f"<{n_frames * n_channels}h"
                        unpacked = struct.unpack(fmt, raw_frames[:len(raw_frames) - (len(raw_frames) % 2)])
                        for i in range(0, len(unpacked), n_channels):
                            samples.append(unpacked[i] / 32768.0)
                    elif sampwidth == 1:  # 8-bit unsigned PCM
                        for i in range(0, len(raw_frames), n_channels):
                            samples.append((raw_frames[i] - 128) / 128.0)
                    elif sampwidth == 4:  # 32-bit float or int
                        fmt = f"<{len(raw_frames)//4}i"
                        unpacked = struct.unpack(fmt, raw_frames[:len(raw_frames) - (len(raw_frames) % 4)])
                        for i in range(0, len(unpacked), n_channels):
                            samples.append(unpacked[i] / 2147483648.0)
                    
                    if samples:
                        return samples, framerate
        except Exception:
            pass

        # Fallback: Byte-level sample extraction for WebM / OGG / PCM stream
        # Treat byte stream as 16-bit signed little-endian with offset past header
        sample_rate = 16000
        header_offset = 44 if len(audio_bytes) > 100 else 0
        raw_data = audio_bytes[header_offset:]
        num_samples = len(raw_data) // 2

        if num_samples == 0:
            return [], sample_rate

        samples = []
        fmt = f"<{num_samples}h"
        try:
            unpacked = struct.unpack(fmt, raw_data[:num_samples * 2])
            samples = [s / 32768.0 for s in unpacked]
        except Exception:
            # Fallback 8-bit
            samples = [(b - 128) / 128.0 for b in raw_data]

        return samples, sample_rate

    def extract_audio_features(
        self, 
        audio_bytes: bytes, 
        reported_duration: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Extract key acoustic features: duration, RMS, Peak, ZCR, SNR, and Audio Quality.
        """
        if not audio_bytes or len(audio_bytes) < settings.MIN_AUDIO_BYTES:
            duration = reported_duration or 0.0
            return {
                "byte_length": len(audio_bytes),
                "duration_seconds": duration,
                "rms_amplitude": 0.0,
                "peak_amplitude": 0.0,
                "zero_crossing_rate": 0.0,
                "snr_db": 0.0,
                "audio_quality": 0.0,
                "is_silent": True,
                "is_too_short": duration < settings.MIN_SPEECH_DURATION,
                "sample_count": 0,
                "sample_rate": 16000
            }

        samples, sample_rate = self.parse_samples(audio_bytes)
        n = len(samples)

        if n == 0:
            duration = reported_duration or 0.0
            return {
                "byte_length": len(audio_bytes),
                "duration_seconds": duration,
                "rms_amplitude": 0.0,
                "peak_amplitude": 0.0,
                "zero_crossing_rate": 0.0,
                "snr_db": 0.0,
                "audio_quality": 0.0,
                "is_silent": True,
                "is_too_short": duration < settings.MIN_SPEECH_DURATION,
                "sample_count": 0,
                "sample_rate": sample_rate
            }

        calc_duration = n / float(sample_rate)
        # Reconcile calculated duration with client reported duration
        if reported_duration and reported_duration > 0.3:
            duration = reported_duration
        else:
            duration = round(calc_duration, 2)

        # RMS and Peak Amplitude
        sum_sq = sum(s * s for s in samples)
        rms = math.sqrt(sum_sq / n)
        peak = max(abs(s) for s in samples)

        # Zero-Crossing Rate (ZCR)
        zcr_count = 0
        for i in range(1, n):
            if (samples[i] >= 0 and samples[i - 1] < 0) or (samples[i] < 0 and samples[i - 1] >= 0):
                zcr_count += 1
        zcr = zcr_count / float(n) if n > 0 else 0.0

        # Frame-level energy analysis for SNR (Signal-to-Noise Ratio)
        frame_size = int(sample_rate * 0.03)  # 30ms frames
        if frame_size <= 0:
            frame_size = 480

        frame_energies = []
        for i in range(0, n, frame_size):
            chunk = samples[i:i + frame_size]
            if chunk:
                frame_rms = math.sqrt(sum(c * c for c in chunk) / len(chunk))
                frame_energies.append(frame_rms)

        if frame_energies:
            sorted_energies = sorted(frame_energies)
            # Noise floor = bottom 15% energy frames
            noise_idx = max(1, int(len(sorted_energies) * 0.15))
            noise_floor = sum(sorted_energies[:noise_idx]) / noise_idx
            noise_floor = max(noise_floor, 0.0001)

            # Signal level = top 50% energy frames
            top_idx = max(1, int(len(sorted_energies) * 0.50))
            signal_level = sum(sorted_energies[-top_idx:]) / top_idx

            snr_ratio = signal_level / noise_floor
            snr_db = 20.0 * math.log10(max(snr_ratio, 1.0))
        else:
            snr_db = 0.0
            noise_floor = 0.001

        # Silence check (RMS < 0.008 or peak < 0.015)
        is_silent = rms < 0.008 or peak < 0.015

        # Audio Quality metric (0.0 to 1.0) based on SNR, dynamic range, and absence of severe clipping
        quality_score = 0.0
        if not is_silent and duration >= settings.MIN_SPEECH_DURATION:
            # SNR component (up to 30dB maps to 0.6)
            snr_component = min(0.6, (snr_db / 30.0) * 0.6)
            # RMS amplitude component (ideal between 0.03 and 0.40)
            rms_component = min(0.3, (rms / 0.15) * 0.3) if rms <= 0.15 else 0.3
            # Clipping penalty
            clipping_ratio = sum(1 for s in samples if abs(s) > 0.98) / float(n)
            clipping_penalty = min(0.2, clipping_ratio * 2.0)

            quality_score = max(0.1, min(1.0, snr_component + rms_component + 0.1 - clipping_penalty))

        return {
            "byte_length": len(audio_bytes),
            "duration_seconds": duration,
            "rms_amplitude": round(rms, 4),
            "peak_amplitude": round(peak, 4),
            "zero_crossing_rate": round(zcr, 4),
            "snr_db": round(snr_db, 1),
            "audio_quality": round(quality_score, 2),
            "is_silent": is_silent,
            "is_too_short": duration < settings.MIN_SPEECH_DURATION,
            "sample_count": n,
            "sample_rate": sample_rate,
            "samples": samples
        }


audio_service = AudioService()
