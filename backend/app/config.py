import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Sahaayak AI Literacy Platform"
    API_V1_STR: str = ""
    SECRET_KEY: str = os.getenv("SECRET_KEY", "sahaayak_super_secret_jwt_key_2026_change_in_prod")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:postgres@localhost:5432/sahaayak_db"
    )
    SQLITE_FALLBACK_URL: str = "sqlite:///./sahaayak.db"

    # AI Configuration
    SARVAM_API_KEY: str = os.getenv("SARVAM_API_KEY", "")
    SARVAM_API_URL: str = os.getenv("SARVAM_API_URL", "https://api.sarvam.ai")

    # LLM Settings (Grok or Ollama)
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "grok")  # "grok", "ollama", or "mock"
    GROK_API_KEY: str = os.getenv("GROK_API_KEY", "")
    GROK_API_URL: str = os.getenv("GROK_API_URL", "https://api.x.ai/v1")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
