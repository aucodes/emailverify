"""Reusable FastAPI dependencies."""

from functools import lru_cache

from fastapi import Depends

from .config import Settings, get_settings
from .libs.email import EmailService


@lru_cache()
def _build_email_service(settings: Settings) -> EmailService:
    return EmailService(
        connection_string=settings.azure_communication_connection_string,
        sender_address=settings.email_sender_address,
        default_recipients=settings.default_notification_recipients,
    )


def get_email_service(
    settings: Settings = Depends(get_settings),
) -> EmailService:
    """Provide a singleton EmailService per process."""

    return _build_email_service(settings)


