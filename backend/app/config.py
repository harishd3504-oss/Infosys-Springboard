import os
import secrets
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, List

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    PROJECT_NAME: str = "Sahaayak AI Literacy Platform"
    API_V1_STR: str = ""
    PORT: int = 5000
    SECRET_KEY: str = "sahaayak_jwt_secret_key_2026_production"
    JWT_SECRET: Optional[str] = None
    JWT_SECRET_KEY: Optional[str] = None
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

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
        return self.JWT_SECRET_KEY or self.JWT_SECRET or self.SECRET_KEY

    @property
    def allowed_origins_list(self) -> List[str]:
        if not self.CORS_ORIGINS or self.CORS_ORIGINS.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

settings = Settings()

