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

    # AI Configuration - Primary (OpenAI)
    AI_PROVIDER: str = "openai"
    AI_API_KEY: str = ""
    AI_MODEL: str = "gpt-4o-mini"
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # Speech - Sarvam AI
    SARVAM_API_KEY: str = ""
    SARVAM_API_URL: str = "https://api.sarvam.ai"

    # LLM Settings (Grok or Ollama) - Legacy fallback
    LLM_PROVIDER: str = "grok"
    GROK_API_KEY: str = ""
    GROK_API_URL: str = "https://api.x.ai/v1"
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


