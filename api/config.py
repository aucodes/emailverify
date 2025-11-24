"""Application configuration and settings."""

from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, BaseSettings, Field


class Settings(BaseSettings):
    """Holds runtime configuration sourced from env variables."""

    azure_communication_connection_string: str = Field(
        ..., env="AZURE_COMMUNICATION_CONNECTION_STRING"
    )
    email_sender_address: str = Field(..., env="EMAIL_SENDER_ADDRESS")
    default_notification_recipients: List[str] = Field(default_factory=list)
    service_base_url: AnyHttpUrl = Field(
        "http://localhost:8000", env="SERVICE_BASE_URL"
    )

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()  # type: ignore[arg-type]


