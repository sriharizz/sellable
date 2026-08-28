import os
from typing import List, Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    APP_ENV: str = "development"
    APP_NAME: str = "SELLABLE"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    SECRET_KEY: str = "sellable-dev-secret-key-change-in-production-32bytesmin"
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/sellable.db"
    DATABASE_SYNC_URL: str = "sqlite:///./data/sellable.db"

    # Execution Mode
    SYSTEM_MODE: Literal["DEMO", "TEST", "BENCHMARK"] = "DEMO"

    # Razorpay Test Mode
    RAZORPAY_KEY_ID: str = "rzp_test_placeholder_key_id"
    RAZORPAY_KEY_SECRET: str = "placeholder_key_secret"
    RAZORPAY_WEBHOOK_SECRET: str = "placeholder_webhook_secret"
    RAZORPAY_BASE_URL: str = "https://api.razorpay.com/v1"

    # AI Configuration
    LLM_PROVIDER: Literal["mock", "openai", "gemini", "groq"] = "mock"
    LLM_MODEL: str = "gemini-2.5-flash"
    LLM_API_KEY: str = "mock-api-key"
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_RETRIES: int = 2
    LLM_TIMEOUT_SECONDS: int = 15

    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    GROQ_API_KEY: str = ""

    # Optional Voice
    VOICE_ENABLED: bool = False
    STT_PROVIDER: str = "faster-whisper"
    TTS_PROVIDER: str = "piper"

    # Optional Vision
    VISION_ENABLED: bool = False
    VISION_PROVIDER: str = "mock"


settings = Settings()
