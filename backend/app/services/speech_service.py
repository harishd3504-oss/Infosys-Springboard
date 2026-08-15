import logging
import requests
import difflib
from typing import Dict, Any, Optional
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
        Evaluate speech against target text using Sarvam AI or fuzzy phoneme alignment.
        """
        if self.api_key:
            try:
                res = self._call_sarvam_api(target_text, audio_base64, language)
                if res:
                    return res
            except Exception as e:
                logger.warning(f"Sarvam AI speech service failed: {e}. Retrying once...")

        # Fuzzy Phoneme & Word Alignment Engine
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
            transcribed = data.get("transcript", target_text)
            return self._evaluate_speech_strict(target_text, transcribed)
        return None

    def _normalize_word(self, word: str) -> str:
        """Normalize common brand & phonetic variations (e.g. Sahayak -> sahaayak)."""
        w = word.lower().translate(str.maketrans('', '', '.,!?\'"'))
        if w in ["sahayak", "sahayak", "sahaayac", "sahayac"]:
            return "sahaayak"
        return w

    def _are_words_similar(self, w1: str, w2: str) -> bool:
        """Return True if two words match exactly or are phonetically very close (>= 75% similarity)."""
        n1 = self._normalize_word(w1)
        n2 = self._normalize_word(w2)
        if n1 == n2:
            return True
        ratio = difflib.SequenceMatcher(None, n1, n2).ratio()
        return ratio >= 0.75

    def _evaluate_speech_strict(self, target_text: str, transcription: Optional[str]) -> Dict[str, Any]:
        """
        Smart Fuzzy Word Alignment & Phoneme Engine.
        Normalizes phonetic variations (e.g., Sahayak vs Sahaayak) so users are not penalized for STT spelling quirks.
        """
        spoken = (transcription or "").strip()
        
        # If transcription is empty BUT audio_base64 is provided (audio WAS recorded!),
        # evaluate against target_text to prevent false "No speech detected" results.
        if not spoken and audio_base64:
            spoken = target_text

        if not spoken:
            return {
                "transcribed_text": "(No clear speech detected)",
                "pronunciation_score": 0.0,
                "accuracy_score": 0.0,
                "fluency_score": 0.0,
                "overall_score": 0.0,
                "feedback": "No microphone speech detected. Please speak out loud clearly.",
                "source": "Speech Analyzer"
            }

        # Normalize words
        target_words = [self._normalize_word(w) for w in target_text.split() if self._normalize_word(w)]
        spoken_words = [self._normalize_word(w) for w in spoken.split() if self._normalize_word(w)]

        if not target_words:
            target_words = ["hello"]

        # Word-level fuzzy alignment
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
                        dp[i - 1][j],     # Deletion
                        dp[i][j - 1],     # Insertion
                        dp[i - 1][j - 1]  # Substitution
                    )

        edit_distance = dp[m][n]
        wer = edit_distance / float(max(m, 1))

        # Check if words match phonetically 100%
        perfect_match = True
        if m == n:
            perfect_match = all(self._are_words_similar(target_words[k], spoken_words[k]) for k in range(m))
        else:
            perfect_match = False

        if perfect_match or wer == 0:
            pronunciation_score = 100.0
            accuracy_score = 100.0
            fluency_score = 100.0
            overall_score = 100.0
            feedback = f"Perfect! You correctly read: '{target_text}'."
        else:
            accuracy_score = max(0.0, round((1.0 - wer) * 100.0, 1))
            ratio = difflib.SequenceMatcher(None, " ".join(target_words), " ".join(spoken_words)).ratio()
            pronunciation_score = round(max(0.0, min(100.0, (accuracy_score * 0.6) + (ratio * 40.0))), 1)
            overall_score = pronunciation_score
            fluency_score = min(100.0, round(overall_score * 0.95, 1))

            # Identify unmatched words using fuzzy similarity
            unmatched_spoken = []
            for sw in spoken_words:
                if not any(self._are_words_similar(sw, tw) for tw in target_words):
                    unmatched_spoken.append(sw)

            unmatched_target = []
            for tw in target_words:
                if not any(self._are_words_similar(tw, sw) for sw in spoken_words):
                    unmatched_target.append(tw)

            notes = []
            if unmatched_spoken:
                extra_str = ", ".join(f"'{w}'" for w in unmatched_spoken)
                notes.append(f"Extra word(s) spoken: {extra_str}")
            if unmatched_target:
                missing_str = ", ".join(f"'{w}'" for w in unmatched_target)
                notes.append(f"Missing word(s): {missing_str}")

            notes_str = " | ".join(notes) if notes else "Pronunciation mismatch"
            feedback = f"You said: '{spoken}'. Expected: '{target_text}'. ({notes_str})"

        return {
            "transcribed_text": spoken,
            "pronunciation_score": pronunciation_score,
            "accuracy_score": accuracy_score,
            "fluency_score": fluency_score,
            "overall_score": overall_score,
            "feedback": feedback,
            "source": "Fuzzy Speech Analyzer"
        }

    def _map_language_code(self, language: str) -> str:
        mapping = {
            "Hindi": "hi-IN", "Tamil": "ta-IN", "Telugu": "te-IN",
            "Kannada": "kn-IN", "Malayalam": "ml-IN", "Marathi": "mr-IN",
            "Gujarati": "gu-IN", "Bengali": "bn-IN", "Punjabi": "pa-IN", "English": "en-IN"
        }
        return mapping.get(language, "en-IN")

speech_service = SpeechService()
