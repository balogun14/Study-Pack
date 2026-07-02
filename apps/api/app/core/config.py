import os
from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # App
    APP_ENV: str = Field(default="development")
    DEBUG: bool = Field(default=True)
    LOG_LEVEL: str = Field(default="DEBUG")
    SECRET_KEY: str = Field(default="dev-secret-change-in-production")

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://studypack:studypack@localhost:5432/studypack"
    )
    DATABASE_URL_SYNC: str = Field(
        default="postgresql://studypack:studypack@localhost:5432/studypack"
    )

    # Supabase
    SUPABASE_URL: str = Field(default="http://localhost:5433")
    SUPABASE_ANON_KEY: str = Field(default="")
    SUPABASE_SERVICE_ROLE_KEY: str = Field(default="")
    SUPABASE_JWT_SECRET: str = Field(default="")

    # Anthropic
    ANTHROPIC_API_KEY: str = Field(default="")
    ANTHROPIC_MODEL: str = Field(default="claude-3-haiku-20240307")

    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0")

    # Email
    SMTP_HOST: str = Field(default="localhost")
    SMTP_PORT: int = Field(default=1025)
    SMTP_USER: str = Field(default="")
    SMTP_PASSWORD: str = Field(default="")
    EMAIL_FROM: str = Field(default="noreply@studypack.local")

    # CORS
    CORS_ORIGINS: List[str] = Field(
        default=[
            "http://localhost:8081",
            "exp://127.0.0.1:8081",
            "http://localhost:19006",
            "http://localhost:3000",
        ]
    )

    # Expo
    EXPO_ACCESS_TOKEN: str = Field(default="")
    EXPO_PROJECT_ID: str = Field(default="")

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def is_development(self) -> bool:
        return self.APP_ENV == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()