"""Typed application settings loaded from environment / .env."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Media Manager API"
    app_version: str = "0.1.0"

    database_url: str = "sqlite:///./app.db"
    # Dev-only default; override with a long random value in any real environment.
    jwt_secret: str = "dev-only-jwt-secret-at-least-32-bytes!!"
    jwt_expires_min: int = 60
    cors_origins: str = "http://localhost:3000"
    storage_root: str = "../storage"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
