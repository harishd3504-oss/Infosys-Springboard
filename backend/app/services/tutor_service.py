import logging
import requests
from typing import Dict, Any, List
from app.config import settings

logger = logging.getLogger(__name__)

class TutorService:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.grok_key = settings.GROK_API_KEY
        self.grok_url = settings.GROK_API_URL
        self.ollama_url = settings.OLLAMA_BASE_URL
        self.ollama_model = settings.OLLAMA_MODEL

    def answer_query(
        self, 
        query: str, 
        language: str = "English", 
        native_language: str = "Hindi",
        lesson_context: str = ""
    ) -> Dict[str, Any]:
        """
        AI Tutor question answering using Grok, Ollama, or rule-based fallback.
        """
        # Try Grok API if configured
        if self.provider == "grok" and self.grok_key:
            try:
                res = self._query_grok(query, language, native_language, lesson_context)
                if res:
                    return res
            except Exception as e:
                logger.warning(f"Grok API error: {e}. Falling back to Ollama / Rule-based engine.")

        # Try Ollama API if configured
        if self.provider == "ollama":
            try:
                res = self._query_ollama(query, language, native_language, lesson_context)
                if res:
                    return res
            except Exception as e:
                logger.warning(f"Ollama API error: {e}. Falling back to Rule-based engine.")

        # Default Rule-Based Literacy AI Tutor Engine
        return self._answer_fallback(query, language, native_language)

    def _query_grok(self, query: str, language: str, native_language: str, lesson_context: str) -> Dict[str, Any]:
        headers = {
            "Authorization": f"Bearer {self.grok_key}",
            "Content-Type": "application/json"
        }
        prompt = (
            f"You are Sahaayak AI Tutor, a patient, encouraging literacy guide for adult neo-learners. "
            f"The learner speaks {native_language} and is learning {language}. "
            f"Keep explanations simple, encouraging, and clear. Context: {lesson_context}\n"
            f"Learner Question: {query}"
        )
        payload = {
            "model": "grok-beta",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.5
        }
        resp = requests.post(f"{self.grok_url}/chat/completions", json=payload, headers=headers, timeout=5)
        if resp.status_code == 200:
            content = resp.json()["choices"][0]["message"]["content"]
            return {
                "answer": content,
                "suggestions": ["Can you give me an example sentence?", "How do I pronounce this?", "Explain another word"],
                "source": "Grok AI"
            }
        return {}

    def _query_ollama(self, query: str, language: str, native_language: str, lesson_context: str) -> Dict[str, Any]:
        prompt = (
            f"You are Sahaayak AI Tutor, helping a beginner learn {language} (native language: {native_language}). "
            f"Question: {query}"
        )
        payload = {
            "model": self.ollama_model,
            "prompt": prompt,
            "stream": False
        }
        resp = requests.post(f"{self.ollama_url}/api/generate", json=payload, timeout=5)
        if resp.status_code == 200:
            content = resp.json().get("response", "")
            return {
                "answer": content,
                "suggestions": ["Tell me a simple story using this", "Practice pronunciation"],
                "source": f"Ollama ({self.ollama_model})"
            }
        return {}

    def _answer_fallback(self, query: str, language: str, native_language: str) -> Dict[str, Any]:
        q_lower = query.lower()
        if "grammar" in q_lower or "rule" in q_lower:
            answer = (
                f"In {language}, sentence structure usually follows Subject + Verb + Object. "
                f"For example: 'I read a book'. Practice repeating simple 3-word sentences to build muscle memory!"
            )
            suggestions = ["Show example sentences", "What is a noun?", "Practice speaking this sentence"]
        elif "pronounce" in q_lower or "say" in q_lower or "speak" in q_lower:
            answer = (
                f"To pronounce words clearly in {language}, break them down into smaller syllables. "
                f"Listen closely to the audio in your practice lessons, speak out loud, and check your pronunciation score on the Voice Practice page!"
            )
            suggestions = ["Go to Voice Practice", "Listen to vocabulary audio", "Give me a tongue twister"]
        elif "meaning" in q_lower or "vocab" in q_lower or "word" in q_lower:
            answer = (
                f"Building vocabulary in {language} is easier when you associate words with daily objects. "
                f"Try labeling things in your home in {language} and using our interactive flashcards every day!"
            )
            suggestions = ["Show daily words", "Generate a vocabulary quiz", "How do I use this in a sentence?"]
        else:
            answer = (
                f"Namaste! I am your Sahaayak AI Tutor. I am here to assist your {language} literacy journey step-by-step. "
                f"You are making fantastic progress! Feel free to ask about grammar, word meanings, or pronunciation anytime."
            )
            suggestions = ["How to improve reading?", "Explain basic grammar", "Give me a daily practice tip"]

        return {
            "answer": answer,
            "suggestions": suggestions,
            "source": "Sahaayak AI Tutor (Adaptive)"
        }

tutor_service = TutorService()
