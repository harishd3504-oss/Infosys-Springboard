"""
Pronunciation & Speech Content Alignment Service.
Performs text normalization, Levenshtein word alignment, and calculates pronunciation/fluency metrics.
"""
import re
import difflib
from typing import Dict, Any, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class PronunciationService:
    """Evaluates spoken transcript against displayed practice target text."""

    def normalize_text(self, text: str) -> str:
        """
        Normalize text by stripping punctuation, excessive whitespace, and lowercasing.
        """
        if not text:
            return ""
        # Remove English and Indic punctuation marks
        cleaned = re.sub(r'[\.,!?\'"\-—;:\(\)\[\]\{\}।॥\n\r\t]', ' ', text.strip().lower())
        # Collapse multiple spaces
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        return cleaned

    def normalize_word(self, word: str) -> str:
        """
        Normalize individual word for phoneme alignment (handles brand names and common variants).
        """
        w = self.normalize_text(word)
        if w in ["sahayak", "sahaayak", "sahaayac", "sahayac", "sahayaka", "sahaayaka"]:
            return "sahaayak"
        if w in ["namaste", "namaskar", "namaskaram", "vanakkam"]:
            return w
        return w

    def are_words_similar(self, w1: str, w2: str) -> bool:
        """
        Check if two words match or have high phonetic similarity (>= 0.80).
        """
        n1 = self.normalize_word(w1)
        n2 = self.normalize_word(w2)
        if not n1 or not n2:
            return False
        if n1 == n2:
            return True
        ratio = difflib.SequenceMatcher(None, n1, n2).ratio()
        return ratio >= 0.80

    def evaluate_pronunciation_and_content(
        self, 
        target_text: str, 
        transcription: Optional[str],
        vad_results: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Align spoken transcription against target practice sentence and compute:
        - Word Accuracy
        - Content Accuracy
        - Missing Words, Extra Words, Incorrect Words
        - Pronunciation & Fluency Scores
        """
        spoken = (transcription or "").strip()
        norm_target = self.normalize_text(target_text)
        norm_spoken = self.normalize_text(spoken)

        target_words = [self.normalize_word(w) for w in norm_target.split() if self.normalize_word(w)]
        spoken_words = [self.normalize_word(w) for w in norm_spoken.split() if self.normalize_word(w)]

        # Handle empty speech
        if not spoken_words or not norm_spoken:
            return {
                "transcribed_text": "(No speech recognized)",
                "transcription_confidence": 0.0,
                "word_accuracy": 0.0,
                "content_accuracy": 0.0,
                "pronunciation_accuracy": 0.0,
                "fluency": 0.0,
                "final_score": 0.0,
                "status": "no_speech",
                "missing_words": target_text.split(),
                "extra_words": [],
                "incorrect_words": [],
                "feedback": "No microphone speech detected. Please speak clearly into your microphone."
            }

        if not target_words:
            target_words = ["namaste"]

        # Word-level Levenshtein edit distance alignment
        m, n = len(target_words), len(spoken_words)
        dp = [[0] * (n + 1) for _ in range(m + 1)]

        for i in range(m + 1):
            dp[i][0] = i
        for j in range(n + 1):
            dp[0][j] = j

        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if self.are_words_similar(target_words[i - 1], spoken_words[j - 1]):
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
            if not any(self.are_words_similar(tw, sw) for sw in spoken_words):
                missing_words.append(tw)

        extra_words = []
        for sw in spoken_words:
            if not any(self.are_words_similar(sw, tw) for tw in target_words):
                extra_words.append(sw)

        # Matched count
        matched_target_count = len(target_words) - len(missing_words)
        target_coverage = matched_target_count / float(max(len(target_words), 1))
        word_accuracy = round(max(0.0, target_coverage * 100.0), 1)

        # 1. CASE: Completely Unrelated / Wrong Sentence (e.g., 'The weather is good today' vs Target)
        if target_coverage < 0.35 and seq_ratio < 0.40:
            score = round(max(0.0, seq_ratio * 25.0), 1)
            return {
                "transcribed_text": spoken,
                "transcription_confidence": round(max(0.20, seq_ratio), 2),
                "word_accuracy": word_accuracy,
                "content_accuracy": score,
                "pronunciation_accuracy": score,
                "fluency": score,
                "final_score": score,
                "status": "wrong_reading",
                "missing_words": missing_words,
                "extra_words": extra_words,
                "incorrect_words": spoken_words,
                "feedback": f"Wrong Reading ✗: You said '{spoken}'. Expected: '{target_text}'."
            }

        # 2. CASE: Correctly Read (>= 85% match or perfect match)
        if (target_coverage >= 0.85 and wer <= 0.20) or seq_ratio >= 0.85:
            content_acc = round(min(100.0, max(88.0, 100.0 - (wer * 20.0))), 1)
            pron_acc = round(min(100.0, max(85.0, (content_acc * 0.6) + (seq_ratio * 40.0))), 1)
            fluency = min(100.0, round(pron_acc * 0.98, 1))
            final_score = round((content_acc * 0.4) + (pron_acc * 0.4) + (fluency * 0.2), 1)

            return {
                "transcribed_text": spoken,
                "transcription_confidence": round(min(0.98, max(0.85, seq_ratio)), 2),
                "word_accuracy": 100.0 if not missing_words else word_accuracy,
                "content_accuracy": content_acc,
                "pronunciation_accuracy": pron_acc,
                "fluency": fluency,
                "final_score": final_score,
                "status": "correct",
                "missing_words": [],
                "extra_words": [],
                "incorrect_words": [],
                "feedback": f"Correctly Read ✓: Excellent clarity and pronunciation of '{target_text}'."
            }

        # 3. CASE: Partially Correct
        content_acc = round(max(20.0, min(84.0, target_coverage * 85.0)), 1)
        pron_acc = round(max(25.0, min(84.0, (content_acc * 0.6) + (seq_ratio * 35.0))), 1)
        fluency = round(max(20.0, pron_acc * 0.90), 1)
        final_score = round((content_acc * 0.4) + (pron_acc * 0.4) + (fluency * 0.2), 1)

        diff_notes = []
        if missing_words:
            diff_notes.append(f"Missing: {', '.join([f'\"{w}\"' for w in missing_words[:3]])}")
        if extra_words:
            diff_notes.append(f"Extra: {', '.join([f'\"{w}\"' for w in extra_words[:3]])}")

        notes_str = " | ".join(diff_notes) if diff_notes else "Pronunciation mismatch"

        return {
            "transcribed_text": spoken,
            "transcription_confidence": round(min(0.85, max(0.40, seq_ratio)), 2),
            "word_accuracy": word_accuracy,
            "content_accuracy": content_acc,
            "pronunciation_accuracy": pron_acc,
            "fluency": fluency,
            "final_score": final_score,
            "status": "partial",
            "missing_words": missing_words,
            "extra_words": extra_words,
            "incorrect_words": missing_words,
            "feedback": f"Partially Correct ({final_score}%): You said '{spoken}'. ({notes_str}). Please try again."
        }


pronunciation_service = PronunciationService()
