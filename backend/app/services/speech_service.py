import logging
import requests
import difflib
import re
from typing import Dict, Any, Optional, List
from app.config import settings

logger = logging.getLogger(__name__)

class SpeechService:
    def __init__(self):
        self.api_key = settings.SARVAM_API_KEY
        self.api_url = settings.SARVAM_API_URL

    def process_voice_recording(
        self, 
        target_text: str, 
        audio_base64: Optional[str] = None, 
        transcription: Optional[str] = None,
        language: str = "English"
    ) -> Dict[str, Any]:
        """
        Evaluate speech against target text using Sarvam AI or phonetic string matching.
        """
        if self.api_key and audio_base64:
            try:
                res = self._call_sarvam_api(target_text, audio_base64, language)
                if res:
                    return res
            except Exception as e:
                logger.warning(f"Sarvam AI speech service notice: {e}")

        # Real Speech Content Comparison & Validation Engine
        return self._evaluate_speech_strict(target_text, transcription)

    def _call_sarvam_api(self, target_text: str, audio_base64: Optional[str], language: str) -> Optional[Dict[str, Any]]:
        headers = {"api-subscription-key": self.api_key}
        payload = {
            "target_text": target_text,
            "audio": audio_base64,
            "language_code": self._map_language_code(language)
        }
        resp = requests.post(f"{self.api_url}/speech-to-text-translate", json=payload, headers=headers, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            transcribed = data.get("transcript", "")
            return self._evaluate_speech_strict(target_text, transcribed)
        return None

    def _normalize_word(self, word: str) -> str:
        """Normalize common brand, phonetic & punctuation variations."""
        if not word:
            return ""
        # Remove common punctuation marks (English and Indic scripts)
        w = re.sub(r'[\.,!?\'"\-—;:\(\)\[\]\{\}।॥]', '', word.strip().lower())
        # Normalize known phoneme/brand variations
        if w in ["sahayak", "sahaayak", "sahaayac", "sahayac", "sahayaka", "sahaayaka"]:
            return "sahaayak"
        if w in ["namaste", "namaskar", "namaskaram", "vanakkam"]:
            return w
        return w

    def _are_words_similar(self, w1: str, w2: str) -> bool:
        """Return True if two words match exactly or are phonetically very close (>= 80% similarity)."""
        n1 = self._normalize_word(w1)
        n2 = self._normalize_word(w2)
        if not n1 or not n2:
            return False
        if n1 == n2:
            return True
        ratio = difflib.SequenceMatcher(None, n1, n2).ratio()
        return ratio >= 0.80

    def _evaluate_speech_strict(self, target_text: str, transcription: Optional[str]) -> Dict[str, Any]:
        """
        Validates the content of the spoken speech against the assigned practice sentence.
        Detects:
        - Correctly Read ✓ (>= 85% match)
        - Partially Correct (40-84% match, highlights missing/extra words)
        - Wrong Reading ✗ (< 40% match, e.g. 'The weather is good today' vs target)
        - No Speech Detected (empty/silence)
        """
        spoken = (transcription or "").strip()

        # Check for empty / silence
        if not spoken:
            return {
                "transcribed_text": "(No speech recognized)",
                "pronunciation_score": 0.0,
                "accuracy_score": 0.0,
                "fluency_score": 0.0,
                "overall_score": 0.0,
                "status": "no_speech",
                "is_correct": False,
                "missing_words": target_text.split(),
                "extra_words": [],
                "feedback": "No microphone speech detected. Please speak clearly into your microphone.",
                "source": "Speech Content Validator"
            }

        # Normalize words
        target_words = [self._normalize_word(w) for w in target_text.split() if self._normalize_word(w)]
        spoken_words = [self._normalize_word(w) for w in spoken.split() if self._normalize_word(w)]

        if not target_words:
            target_words = ["namaste"]
        if not spoken_words:
            spoken_words = [""]

        # Word-level Levenshtein edit distance alignment
        m, n = len(target_words), len(spoken_words)
        dp = [[0] * (n + 1) for _ in range(m + 1)]

        for i in range(m + 1):
            dp[i][0] = i
        for j in range(n + 1):
            dp[0][j] = j

        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if self._are_words_similar(target_words[i - 1], spoken_words[j - 1]):
                    dp[i][j] = dp[i - 1][j - 1]
                else:
                    dp[i][j] = 1 + min(
                        dp[i - 1][j],     # Deletion (missing word)
                        dp[i][j - 1],     # Insertion (extra word)
                        dp[i - 1][j - 1]  # Substitution (mispronounced word)
                    )

        edit_distance = dp[m][n]
        wer = edit_distance / float(max(m, 1))

        # Overall Sequence Match Ratio
        seq_ratio = difflib.SequenceMatcher(None, " ".join(target_words), " ".join(spoken_words)).ratio()

        # Identify missing and extra words
        missing_words = []
        for tw in target_words:
            if not any(self._are_words_similar(tw, sw) for sw in spoken_words):
                missing_words.append(tw)

        extra_words = []
        for sw in spoken_words:
            if not any(self._are_words_similar(sw, tw) for tw in target_words):
                extra_words.append(sw)

        # Word accuracy ratio based on matched target words
        matched_target_count = len(target_words) - len(missing_words)
        target_coverage = matched_target_count / float(max(len(target_words), 1))

        # 1. CASE: Completely Unrelated / Wrong Sentence (e.g. "The weather is good today")
        # When target coverage is low (< 35%) and sequence ratio is low (< 40%)
        if target_coverage < 0.35 and seq_ratio < 0.40:
            accuracy_score = round(max(0.0, seq_ratio * 20.0), 1)
            pronunciation_score = accuracy_score
            fluency_score = accuracy_score
            overall_score = accuracy_score
            return {
                "transcribed_text": spoken,
                "pronunciation_score": pronunciation_score,
                "accuracy_score": accuracy_score,
                "fluency_score": fluency_score,
                "overall_score": overall_score,
                "status": "wrong_reading",
                "is_correct": False,
                "missing_words": missing_words,
                "extra_words": extra_words,
                "feedback": f"Wrong Reading ✗: You read a different sentence ('{spoken}'). Please read the displayed sentence: '{target_text}'.",
                "source": "Speech Content Validator"
            }

        # 2. CASE: Correctly Read (>= 85% match or perfect match)
        if (target_coverage >= 0.85 and wer <= 0.20) or seq_ratio >= 0.85:
            accuracy_score = round(min(100.0, max(90.0, 100.0 - (wer * 20.0))), 1)
            pronunciation_score = round(min(100.0, max(90.0, (accuracy_score * 0.6) + (seq_ratio * 40.0))), 1)
            fluency_score = min(100.0, round(pronunciation_score * 0.98, 1))
            overall_score = round((accuracy_score + pronunciation_score + fluency_score) / 3.0, 1)
            return {
                "transcribed_text": spoken,
                "pronunciation_score": pronunciation_score,
                "accuracy_score": accuracy_score,
                "fluency_score": fluency_score,
                "overall_score": overall_score,
                "status": "correct",
                "is_correct": True,
                "missing_words": [],
                "extra_words": [],
                "feedback": f"Correctly Read ✓: Excellent clarity and pronunciation of '{target_text}'.",
                "source": "Speech Content Validator"
            }

        # 3. CASE: Partially Correct (Mismatch detected)
        accuracy_score = round(max(15.0, min(84.0, target_coverage * 80.0)), 1)
        pronunciation_score = round(max(20.0, min(84.0, (accuracy_score * 0.6) + (seq_ratio * 35.0))), 1)
        fluency_score = round(max(20.0, pronunciation_score * 0.9), 1)
        overall_score = round((accuracy_score + pronunciation_score + fluency_score) / 3.0, 1)

        diff_notes = []
        if missing_words:
            diff_notes.append("Missing: " + ", ".join('"' + w + '"' for w in missing_words[:4]))
        if extra_words:
            diff_notes.append("Extra: " + ", ".join('"' + w + '"' for w in extra_words[:4]))

        notes_str = " | ".join(diff_notes) if diff_notes else "Pronunciation mismatch"

        return {
            "transcribed_text": spoken,
            "pronunciation_score": pronunciation_score,
            "accuracy_score": accuracy_score,
            "fluency_score": fluency_score,
            "overall_score": overall_score,
            "status": "partial",
            "is_correct": False,
            "missing_words": missing_words,
            "extra_words": extra_words,
            "feedback": f"Partially Correct ({overall_score}%): You said '{spoken}'. ({notes_str}). Please try reading the complete sentence again.",
            "source": "Speech Content Validator"
        }

    def _map_language_code(self, language: str) -> str:
        mapping = {
            "Hindi": "hi-IN", "Tamil": "ta-IN", "Telugu": "te-IN",
            "Kannada": "kn-IN", "Malayalam": "ml-IN", "Marathi": "mr-IN",
            "Gujarati": "gu-IN", "Bengali": "bn-IN", "Punjabi": "pa-IN", "English": "en-IN"
        }
        return mapping.get(language, "en-IN")

speech_service = SpeechService()

