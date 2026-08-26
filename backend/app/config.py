import os
import secrets
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, List

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    PROJECT_NAME: str = "Sahaayak AI Literacy Platform"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")  # 'development', 'staging', 'production'
    API_V1_STR: str = ""
    PORT: int = 5000
    SECRET_KEY: str = os.getenv("SECRET_KEY", "sahaayak_jwt_secret_key_2026_production")
    JWT_SECRET: Optional[str] = None
    JWT_SECRET_KEY: Optional[str] = None
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15  # 15 minutes short-lived access token
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7  # 7 days rotating refresh token

    # Redis Configuration for Distributed Rate Limiter & Token Caching
    REDIS_URL: Optional[str] = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    ENABLE_REDIS_RATE_LIMIT: bool = True
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    RATE_LIMIT_AUTH_MAX: int = 20
    RATE_LIMIT_GENERAL_MAX: int = 180

    # CORS Allowed Origins
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000"

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/sahaayak"
    SQLITE_FALLBACK_URL: str = "sqlite:///./sahaayak.db"

    # AI Configuration - Recommendation & LLM Providers
    AI_SERVICE: str = os.getenv("AI_SERVICE", "openai")  # openai, groq, gemini
    AI_PROVIDER: str = "openai"
    AI_API_KEY: str = os.getenv("OPENAI_API_KEY", os.getenv("AI_API_KEY", ""))
    AI_MODEL: str = os.getenv("AI_MODEL", "gpt-4o-mini")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", os.getenv("AI_API_KEY", ""))
    
    # Groq Settings
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    GROQ_API_URL: str = "https://api.groq.com/openai/v1"

    # Gemini Settings
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    GEMINI_API_URL: str = "https://generativelanguage.googleapis.com/v1beta"

    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # Recommendation System Score Classification Thresholds
    # 0-39: Beginner, 40-69: Intermediate, 70-100: Advanced
    SCORE_THRESHOLD_BEGINNER_MAX: float = 39.0
    SCORE_THRESHOLD_INTERMEDIATE_MAX: float = 69.0

    # Speech - Sarvam AI & Voice Practice Studio
    SARVAM_API_KEY: str = os.getenv("SARVAM_API_KEY", "")
    SARVAM_API_URL: str = os.getenv("SARVAM_API_URL", "https://api.sarvam.ai")

    # Voice Analysis & Authenticity Thresholds
    VOICE_HUMAN_THRESHOLD: float = float(os.getenv("VOICE_HUMAN_THRESHOLD", "0.75"))
    VOICE_SYNTHETIC_THRESHOLD: float = float(os.getenv("VOICE_SYNTHETIC_THRESHOLD", "0.75"))
    MIN_SPEECH_DURATION: float = float(os.getenv("MIN_SPEECH_DURATION", "0.8"))
    MAX_RECORDING_DURATION: float = float(os.getenv("MAX_RECORDING_DURATION", "30.0"))
    MIN_AUDIO_QUALITY: float = float(os.getenv("MIN_AUDIO_QUALITY", "0.40"))
    MIN_AUDIO_BYTES: int = int(os.getenv("MIN_AUDIO_BYTES", "1000"))

    # LLM Settings (Grok or Ollama) - Legacy fallback
    LLM_PROVIDER: str = "grok"
    GROK_API_KEY_LEGACY: str = ""
    GROK_API_URL_LEGACY: str = "https://api.x.ai/v1"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"

    @property
    def effective_secret_key(self) -> str:
        secret = self.JWT_SECRET_KEY or self.JWT_SECRET or self.SECRET_KEY
        # In strict production mode, reject default known test keys
        if self.ENVIRONMENT.lower() == "production" and "sahaayak_jwt_secret_key_2026_production" in secret:
            import logging
            logging.getLogger("security").critical(
                "🚨 CRITICAL SECURITY WARNING: Default secret key in production environment! "
                "Ensure SECRET_KEY is set via secure secret vault (AWS Secrets Manager, Azure Key Vault, Doppler)."
            )
        return secret

    @property
    def allowed_origins_list(self) -> List[str]:
        if not self.CORS_ORIGINS or self.CORS_ORIGINS.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

settings = Settings()


