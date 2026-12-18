from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path
import os
import secrets
from pydantic import Field

def local_secret():
    path = Path(".raktsetu-secret")
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(secrets.token_urlsafe(48))
    except FileExistsError:
        pass
    return path.read_text().strip()



class Settings(BaseSettings):
    database_url: str = "sqlite:///./raktsetu.db"
    secret_key: str = Field(default_factory=local_secret, min_length=32)
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    frontend_url: str = "http://localhost:5173"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    supabase_url: str = ""
    supabase_anon_key: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
