"""
Voice Authenticity & Anti-Spoofing Service.
Analyzes acoustic waveform and spectral characteristics to evaluate Human vs Synthetic/TTS voice probabilities.
"""
import math
import statistics
from typing import Dict, Any, List, Tuple, Optional
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class VoiceAuthenticityService:
    """
    Acoustic Anti-Spoofing & Voice Authenticity Detector.
    Extracts pitch dynamics, spectral flatness, energy entropy, and robotic periodicity signatures.
    """

    def analyze_voice_authenticity(
        self, 
        audio_features: Dict[str, Any], 
        vad_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Evaluate acoustic properties to determine if the recording is genuine human speech or synthetic/machine TTS.
        Returns probabilistic assessment: human_probability, synthetic_probability, confidence, and classification.
        """
        samples: List[float] = audio_features.get("samples", [])
        sample_rate: int = audio_features.get("sample_rate", 16000)
        duration: float = audio_features.get("duration_seconds", 0.0)
        is_silent = audio_features.get("is_silent", False)
        speech_detected = vad_results.get("speech_detected", False)

        # Insufficient or silent audio cannot be reliably classified
        if is_silent or len(samples) < int(sample_rate * 0.4) or duration < settings.MIN_SPEECH_DURATION:
            return {
                "classification": "unknown",
                "human_probability": 0.50,
                "synthetic_probability": 0.50,
                "confidence": 0.0,
                "pitch_variability": 0.0,
                "spectral_flatness": 0.0,
                "energy_entropy": 0.0,
                "details": {
                    "reason": "Insufficient vocal data for acoustic anti-spoofing verification."
                }
            }

        # 1. Pitch Estimation & Jitter Analysis (Autocorrelation on 40ms frames)
        pitch_estimates = self._extract_pitch_contour(samples, sample_rate)

        # 2. Spectral Flatness Analysis
        spectral_flatness = self._estimate_spectral_flatness(samples, sample_rate)

        # 3. Energy Dynamic Entropy & Pause Naturalness
        energy_entropy = self._estimate_energy_entropy(samples, sample_rate)

        # 4. Syllabic Cadence & Jitter Variation
        pitch_std = statistics.stdev(pitch_estimates) if len(pitch_estimates) > 2 else 0.0
        pitch_mean = statistics.mean(pitch_estimates) if pitch_estimates else 150.0

        # Pitch variation coefficient (std / mean)
        pitch_cv = (pitch_std / pitch_mean) if pitch_mean > 0 else 0.0

        # Calculate Indicators:
        # - Natural human speech typically has pitch_cv between 0.08 and 0.40
        # - Monotone or synthetic TTS often has pitch_cv < 0.05 (too flat) or unnaturally rigid periodicity
        # - Natural human energy entropy is between 0.40 and 0.85
        # - Synthetic vocoders often exhibit high unnatural spectral flatness (> 0.65) or overly smoothed formants

        score_components = []

        # Pitch dynamics score
        if 0.07 <= pitch_cv <= 0.45:
            # Healthy natural human pitch fluctuation
            pitch_score = min(1.0, 0.60 + (pitch_cv * 1.5))
        elif pitch_cv < 0.04:
            # Robotic/flat synthetic voice signature
            pitch_score = 0.20 + (pitch_cv * 2.0)
        else:
            # Moderate variation
            pitch_score = 0.55
        score_components.append(pitch_score)

        # Spectral flatness score (natural human speech has distinct harmonic peaks -> moderate-to-low flatness 0.15 - 0.55)
        if 0.15 <= spectral_flatness <= 0.55:
            spec_score = 0.85
        elif spectral_flatness > 0.65:
            # High noise or vocoder artifact
            spec_score = 0.30
        else:
            spec_score = 0.60
        score_components.append(spec_score)

        # Energy entropy score
        if 0.35 <= energy_entropy <= 0.85:
            entropy_score = 0.85
        else:
            entropy_score = 0.45
        score_components.append(entropy_score)

        # Weighted human probability
        raw_human_prob = (score_components[0] * 0.45) + (score_components[1] * 0.30) + (score_components[2] * 0.25)
        
        # Clamp to realistic non-dogmatic probabilities (never claim 100% certainty)
        human_prob = max(0.05, min(0.96, raw_human_prob))
        synthetic_prob = round(1.0 - human_prob, 2)
        human_prob = round(human_prob, 2)

        # Confidence metric based on duration and audio quality
        audio_quality = vad_results.get("audio_quality", 0.70)
        duration_factor = min(1.0, duration / 3.0)
        confidence = round(min(0.95, max(0.30, (audio_quality * 0.6) + (duration_factor * 0.4))), 2)

        # Classification decision based on configured thresholds
        human_thresh = settings.VOICE_HUMAN_THRESHOLD
        synth_thresh = settings.VOICE_SYNTHETIC_THRESHOLD

        if confidence < 0.35:
            classification = "unknown"
        elif human_prob >= human_thresh:
            classification = "human" if confidence >= 0.75 else "likely_human"
        elif synthetic_prob >= synth_thresh:
            classification = "synthetic" if confidence >= 0.75 else "likely_synthetic"
        elif human_prob > 0.55:
            classification = "likely_human"
        elif synthetic_prob > 0.55:
            classification = "likely_synthetic"
        else:
            classification = "unknown"

        return {
            "classification": classification,
            "human_probability": human_prob,
            "synthetic_probability": synthetic_prob,
            "confidence": confidence,
            "pitch_variability": round(pitch_cv, 3),
            "spectral_flatness": round(spectral_flatness, 3),
            "energy_entropy": round(energy_entropy, 3),
            "details": {
                "pitch_mean_hz": round(pitch_mean, 1),
                "pitch_std_hz": round(pitch_std, 1),
                "pitch_cv": round(pitch_cv, 3),
                "spectral_flatness": round(spectral_flatness, 3),
                "energy_entropy": round(energy_entropy, 3)
            }
        }

    def _extract_pitch_contour(self, samples: List[float], sample_rate: int) -> List[float]:
        """
        Estimate pitch (F0) across 40ms frames using normalized autocorrelation.
        Human fundamental frequency typically falls between 70 Hz and 350 Hz.
        """
        frame_len = int(sample_rate * 0.040)  # 40ms
        hop_len = int(sample_rate * 0.020)    # 20ms
        min_lag = int(sample_rate / 350.0)    # max ~350Hz
        max_lag = int(sample_rate / 70.0)     # min ~70Hz

        pitch_estimates = []
        n = len(samples)

        for start in range(0, n - frame_len + 1, hop_len):
            chunk = samples[start:start + frame_len]
            # Check frame energy
            rms = math.sqrt(sum(x * x for x in chunk) / frame_len)
            if rms < 0.02:
                continue

            # Autocorrelation for pitch lag
            best_lag = 0
            best_val = 0.0
            r0 = sum(x * x for x in chunk)
            if r0 <= 0:
                continue

            for lag in range(min_lag, min(max_lag, len(chunk) - 1)):
                r_lag = sum(chunk[i] * chunk[i + lag] for i in range(len(chunk) - lag))
                norm_r = r_lag / r0
                if norm_r > best_val:
                    best_val = norm_r
                    best_lag = lag

            if best_lag > 0 and best_val > 0.35:
                freq = sample_rate / float(best_lag)
                if 70.0 <= freq <= 350.0:
                    pitch_estimates.append(freq)

        return pitch_estimates

    def _estimate_spectral_flatness(self, samples: List[float], sample_rate: int) -> float:
        """
        Estimate spectral flatness across audio frames (ratio of geometric mean to arithmetic mean of energy bands).
        """
        frame_len = int(sample_rate * 0.030)  # 30ms
        if frame_len <= 0 or len(samples) < frame_len:
            return 0.35

        flatness_values = []
        for start in range(0, len(samples) - frame_len + 1, frame_len):
            chunk = samples[start:start + frame_len]
            # Band energies across sub-bands
            sub_bands = 8
            band_size = len(chunk) // sub_bands
            band_energies = []
            for b in range(sub_bands):
                sub = chunk[b * band_size:(b + 1) * band_size]
                e = sum(x * x for x in sub) + 1e-7
                band_energies.append(e)

            arithmetic_mean = sum(band_energies) / len(band_energies)
            # Geometric mean via log sum
            log_mean = sum(math.log(e) for e in band_energies) / len(band_energies)
            geometric_mean = math.exp(log_mean)

            flatness = geometric_mean / arithmetic_mean if arithmetic_mean > 0 else 0.0
            flatness_values.append(min(1.0, flatness))

        return statistics.mean(flatness_values) if flatness_values else 0.35

    def _estimate_energy_entropy(self, samples: List[float], sample_rate: int) -> float:
        """
        Estimate Shannon entropy of frame energy distribution.
        """
        frame_len = int(sample_rate * 0.025)
        if frame_len <= 0 or len(samples) < frame_len:
            return 0.50

        energies = []
        for start in range(0, len(samples) - frame_len + 1, frame_len):
            chunk = samples[start:start + frame_len]
            e = sum(x * x for x in chunk) + 1e-6
            energies.append(e)

        total_e = sum(energies)
        if total_e <= 0:
            return 0.0

        probs = [e / total_e for e in energies]
        entropy = -sum(p * math.log2(p) for p in probs if p > 0)
        max_entropy = math.log2(len(energies)) if len(energies) > 1 else 1.0

        normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0.50
        return min(1.0, max(0.0, normalized_entropy))


voice_authenticity_service = VoiceAuthenticityService()
