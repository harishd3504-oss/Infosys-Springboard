import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    PROJECT_NAME: str = "Sahaayak AI Literacy Platform"
    API_V1_STR: str = ""
    PORT: int = 5000
    SECRET_KEY: str = "sahaayak_super_secret_jwt_key_2026_change_in_prod"
    JWT_SECRET: Optional[str] = None
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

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
        return self.JWT_SECRET or self.SECRET_KEY

settings = Settings()
