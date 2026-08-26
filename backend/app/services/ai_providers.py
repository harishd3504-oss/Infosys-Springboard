"""
AI Provider Abstraction Layer for Recommendation System.
Provides a unified interface across Groq, Gemini, OpenAI, and custom providers.
"""
import abc
import json
import logging
from typing import Optional, Dict, Any
import httpx
from app.config import settings

logger = logging.getLogger(__name__)


class AIProviderError(Exception):
    """Base exception for AI provider communication errors."""
    pass


class AIRecommendationProvider(abc.ABC):
    """Abstract Base Class for AI Recommendation Providers."""

    @property
    @abc.abstractmethod
    def provider_name(self) -> str:
        """Return the provider identifier name."""
        pass

    @abc.abstractmethod
    def generate(self, prompt: str) -> str:
        """
        Send a prompt to the AI provider and return the raw response string.
        
        Args:
            prompt: The formatted prompt string.
            
        Returns:
            Raw string response from the AI provider.
            
        Raises:
            AIProviderError: If the API call fails or times out.
        """
        pass


class GroqProvider(AIRecommendationProvider):
    """Groq Cloud LLM Provider (e.g., LLaMA-3.3-70b-versatile, Mixtral)."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or settings.GROQ_API_KEY
        self.model = model or settings.GROQ_MODEL
        self.base_url = (base_url or settings.GROQ_API_URL).rstrip("/")
        self.timeout = 30.0

    @property
    def provider_name(self) -> str:
        return "groq"

    def generate(self, prompt: str) -> str:
        if not self.api_key:
            raise AIProviderError("GROQ_API_KEY is not configured.")

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a professional educational curriculum and course recommendation system. You always respond in valid JSON only without markdown formatting."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.2,
            "response_format": {"type": "json_object"}
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            logger.error(f"Groq API HTTP error: {e.response.status_code} - {e.response.text}")
            raise AIProviderError(f"Groq API error: {e.response.status_code}") from e
        except Exception as e:
            logger.error(f"Groq API request failed: {str(e)}")
            raise AIProviderError(f"Groq request failure: {str(e)}") from e


class GeminiProvider(AIRecommendationProvider):
    """Google Gemini AI Provider (e.g., gemini-1.5-flash, gemini-1.5-pro)."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model = model or settings.GEMINI_MODEL
        self.base_url = (base_url or settings.GEMINI_API_URL).rstrip("/")
        self.timeout = 30.0

    @property
    def provider_name(self) -> str:
        return "gemini"

    def generate(self, prompt: str) -> str:
        if not self.api_key:
            raise AIProviderError("GEMINI_API_KEY is not configured.")

        url = f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json"
            }
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                candidates = data.get("candidates", [])
                if not candidates:
                    raise AIProviderError("Gemini returned empty candidate list.")
                text = candidates[0]["content"]["parts"][0]["text"]
                return text
        except httpx.HTTPStatusError as e:
            logger.error(f"Gemini API HTTP error: {e.response.status_code} - {e.response.text}")
            raise AIProviderError(f"Gemini API error: {e.response.status_code}") from e
        except Exception as e:
            logger.error(f"Gemini API request failed: {str(e)}")
            raise AIProviderError(f"Gemini request failure: {str(e)}") from e


class OpenAIProvider(AIRecommendationProvider):
    """OpenAI LLM Provider (e.g., gpt-4o-mini, gpt-4o)."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or settings.OPENAI_API_KEY or settings.AI_API_KEY
        self.model = model or settings.AI_MODEL
        self.timeout = 30.0

    @property
    def provider_name(self) -> str:
        return "openai"

    def generate(self, prompt: str) -> str:
        if not self.api_key:
            raise AIProviderError("OPENAI_API_KEY is not configured.")

        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a professional educational curriculum and course recommendation system. You always respond in valid JSON only without markdown formatting."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.2,
            "response_format": {"type": "json_object"}
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            logger.error(f"OpenAI API HTTP error: {e.response.status_code} - {e.response.text}")
            raise AIProviderError(f"OpenAI API error: {e.response.status_code}") from e
        except Exception as e:
            logger.error(f"OpenAI API request failed: {str(e)}")
            raise AIProviderError(f"OpenAI request failure: {str(e)}") from e


class MockAIProvider(AIRecommendationProvider):
    """Mock Provider for deterministic unit testing and offline development."""

    def __init__(self, mock_response: Optional[str] = None, provider_id: str = "mock"):
        self._response = mock_response or "{}"
        self._provider_id = provider_id

    @property
    def provider_name(self) -> str:
        return self._provider_id

    def set_mock_response(self, response: str):
        self._response = response

    def generate(self, prompt: str) -> str:
        if isinstance(self._response, Exception):
            raise self._response
        return self._response


def get_ai_provider(ai_service: Optional[str] = None) -> AIRecommendationProvider:
    """
    Factory function to retrieve the configured or requested AI recommendation provider.
    
    Args:
        ai_service: Optional provider name ('groq', 'gemini', 'openai', 'mock', etc.)
        
    Returns:
        Instance of AIRecommendationProvider.
        
    Raises:
        ValueError: If an unsupported provider name is specified.
    """
    selected = (ai_service or settings.AI_SERVICE or settings.AI_PROVIDER or "openai").strip().lower()

    if selected == "groq":
        return GroqProvider()
    elif selected in ("gemini", "google"):
        return GeminiProvider()
    elif selected in ("openai", "gpt"):
        return OpenAIProvider()
    elif selected == "mock":
        return MockAIProvider()
    else:
        raise ValueError(
            f"Unsupported AI provider: '{selected}'. Supported providers are: 'groq', 'gemini', 'openai', 'mock'."
        )
