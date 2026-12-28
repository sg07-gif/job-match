"""Settings read from environment variables. No secrets live in the code."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    db_path: str = os.getenv("JOBMATCH_DB_PATH", "jobmatch.db")
    model: str = os.getenv("JOBMATCH_MODEL", "groq:openai/gpt-oss-120b")
    fallback_model: str = os.getenv("JOBMATCH_FALLBACK_MODEL", "groq:llama-3.3-70b-versatile")
    profile_path: str = os.getenv("JOBMATCH_PROFILE_PATH", "profile.txt")
    cors_origins: str = os.getenv("JOBMATCH_CORS_ORIGINS", "http://localhost:5173")


settings = Settings()
