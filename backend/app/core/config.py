"""Central application configuration, loaded from environment / .env."""
from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- App ---
    APP_NAME: str = "KrishiVani AI"
    ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # --- Security ---
    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ALGORITHM: str = "HS256"

    # --- CORS ---
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # --- Database ---
    # SQLite by default for zero-setup local dev; swap DATABASE_URL for a
    # Postgres/Supabase DSN in production (models are written to be portable).
    DATABASE_URL: str = "sqlite:///./krishivani.db"

    # --- Redis (optional response / weather-market cache) ---
    REDIS_URL: str = ""

    # --- LLM (Groq — OpenAI-compatible, hosts Llama 3 / Qwen / Whisper) ---
    GROQ_API_KEY: str = ""
    GROQ_LLM_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_STT_MODEL: str = "whisper-large-v3-turbo"
    LLM_PROVIDER: str = "groq"  # swappable: groq | ollama | openai
    LLM_TEMPERATURE: float = 0.3

    # --- Ollama (optional local fallback) ---
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.1"

    # --- RAG ---
    EMBEDDING_MODEL: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    CHROMA_PERSIST_DIR: str = "./data/chroma"
    KNOWLEDGE_SOURCE_DIR: str = "./data/knowledge_sources"
    RAG_TOP_K: int = 4
    CHUNK_SIZE: int = 220  # words per chunk
    CHUNK_OVERLAP: int = 40  # words of overlap between consecutive chunks

    # --- TTS ---
    TTS_PROVIDER: str = "edge-tts"

    # --- External data (left empty -> services fall back to seeded/cached data) ---
    OPENWEATHER_API_KEY: str = ""
    DATA_GOV_IN_API_KEY: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
