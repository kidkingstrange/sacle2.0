"""
config.py
Centralised settings — loaded from .env via pydantic-settings.
All sensitive values must be set as environment variables.
Never hardcode secrets here.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "Scale Conference API"
    app_version: str = "1.0.0"
    debug: bool = False
    app_env: str = "development"
    frontend_url: str = ""
    secret_key: str = ""

    # MongoDB
    mongodb_url: str = ""
    mongodb_db_name: str = "scale_conference"

    # Paystack
    paystack_secret_key: str = ""
    paystack_public_key: str = ""
    paystack_webhook_secret: str = ""

    # Brevo
    brevo_api_key: str = ""
    gmail_address: str = ""
    ses_sender_name: str = "Scale Conference"
    admin_notification_email: str = ""

    # Admin
    admin_username: str = "admin"
    admin_password: str = ""

    # Ticket
    ticket_base_url: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()