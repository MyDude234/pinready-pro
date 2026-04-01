import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    secret_key: str = "change-me-in-production"
    base_url: str = "http://localhost:8000"
    frontend_url: str = "http://localhost:3000"

    database_url: str = "postgresql://pinready:pinready@localhost:5432/pinready"
    redis_url: str = "redis://localhost:6379/0"

    openai_api_key: str = ""

    pinterest_client_id: str = ""
    pinterest_client_secret: str = ""
    pinterest_redirect_uri: str = "http://localhost:8000/auth/pinterest/callback"

    amazon_associate_tag: str = ""

    @property
    def port(self) -> int:
        return int(os.environ.get("PORT", "8000"))


@lru_cache
def get_settings() -> Settings:
    return Settings()
