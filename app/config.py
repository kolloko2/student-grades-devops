from functools import lru_cache
import secrets
import socket

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Student Grades API"
    app_env: str = "development"
    database_url: str = "sqlite:///./grades.db"
    max_grade_attempts: int = 3
    auth_secret_key: str = Field(default_factory=lambda: secrets.token_hex(32))
    auth_token_ttl_seconds: int = 3600
    app_version: str = "development"
    instance_id: str = Field(default_factory=socket.gethostname)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
