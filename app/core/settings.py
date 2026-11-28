"""Load and validate non-secret application settings."""

from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Mapping


VALID_ENVIRONMENTS = {"development", "test", "production"}
VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


@dataclass(frozen=True)
class Settings:
    app_env: str
    app_log_level: str
    mysql_host: str
    mysql_port: int
    mysql_database: str
    mysql_user: str
    mysql_password: str = field(repr=False)
    hubspot_access_token: str = field(default="", repr=False)
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = ""
    ollama_timeout_seconds: int = 60
    google_sheets_credentials_file: str = ""
    google_sheets_token_file: str = "secrets/google-sheets-token.json"
    google_sheets_spreadsheet_id: str = ""
    google_sheets_range: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = field(default="", repr=False)
    smtp_password: str = field(default="", repr=False)
    smtp_from_email: str = ""
    approval_notification_email: str = ""
    email_notifications_enabled: bool = False


class ConfigurationError(ValueError):
    """Raised when application settings contain an invalid value."""


def load_settings(environ: Mapping[str, str] | None = None) -> Settings:
    """Load settings from environment variables and apply safe defaults."""
    if environ is None:
        from dotenv import load_dotenv

        project_root = Path(__file__).resolve().parents[2]
        load_dotenv(project_root / ".env", override=False)
        values = dict(os.environ)
        # Streamlit Community Cloud exposes app secrets through st.secrets, not
        # environment variables. Keep local environment variables authoritative.
        try:
            import streamlit as st

            for key, value in st.secrets.items():
                if not isinstance(value, Mapping):
                    values.setdefault(key, str(value))
        except Exception:
            # The settings loader also runs in CLI tools and offline tests where
            # Streamlit secrets may not be available.
            pass
    else:
        values = environ
    app_env = values.get("APP_ENV", "development").strip().lower()
    log_level = values.get("APP_LOG_LEVEL", "INFO").strip().upper()
    database = values.get("MYSQL_DATABASE", "wellspring_gtm").strip()
    ollama_base_url = values.get(
        "OLLAMA_BASE_URL", "http://127.0.0.1:11434"
    ).strip().rstrip("/")
    ollama_model = values.get("OLLAMA_MODEL", "").strip()
    google_credentials = values.get("GOOGLE_SHEETS_CREDENTIALS_FILE", "").strip()
    google_token = values.get(
        "GOOGLE_SHEETS_TOKEN_FILE", "secrets/google-sheets-token.json"
    ).strip()
    google_spreadsheet_id = values.get("GOOGLE_SHEETS_SPREADSHEET_ID", "").strip()
    google_range = values.get("GOOGLE_SHEETS_RANGE", "").strip()
    email_enabled_text = values.get("EMAIL_NOTIFICATIONS_ENABLED", "false").strip().lower()
    if email_enabled_text not in {"true", "false"}:
        raise ConfigurationError("EMAIL_NOTIFICATIONS_ENABLED must be true or false.")
    try:
        smtp_port = int(values.get("SMTP_PORT", "587"))
    except ValueError as error:
        raise ConfigurationError("SMTP_PORT must be a valid port number.") from error
    if not 1 <= smtp_port <= 65535:
        raise ConfigurationError("SMTP_PORT must be between 1 and 65535.")

    if app_env not in VALID_ENVIRONMENTS:
        raise ConfigurationError("APP_ENV must be development, test, or production.")
    if log_level not in VALID_LOG_LEVELS:
        raise ConfigurationError("APP_LOG_LEVEL must be a standard logging level.")
    if database != "wellspring_gtm":
        raise ConfigurationError("MYSQL_DATABASE must be wellspring_gtm for database isolation.")

    try:
        port = int(values.get("MYSQL_PORT", "3306"))
    except ValueError as error:
        raise ConfigurationError("MYSQL_PORT must be a valid port number.") from error
    if not 1 <= port <= 65535:
        raise ConfigurationError("MYSQL_PORT must be between 1 and 65535.")

    try:
        ollama_timeout = int(values.get("OLLAMA_TIMEOUT_SECONDS", "60"))
    except ValueError as error:
        raise ConfigurationError(
            "OLLAMA_TIMEOUT_SECONDS must be a valid number of seconds."
        ) from error
    if not 1 <= ollama_timeout <= 600:
        raise ConfigurationError("OLLAMA_TIMEOUT_SECONDS must be between 1 and 600.")

    return Settings(
        app_env=app_env,
        app_log_level=log_level,
        mysql_host=values.get("MYSQL_HOST", "127.0.0.1").strip(),
        mysql_port=port,
        mysql_database=database,
        mysql_user=values.get("MYSQL_USER", "").strip(),
        mysql_password=values.get("MYSQL_PASSWORD", ""),
        hubspot_access_token=values.get("HUBSPOT_ACCESS_TOKEN", "").strip(),
        ollama_base_url=ollama_base_url,
        ollama_model=ollama_model,
        ollama_timeout_seconds=ollama_timeout,
        google_sheets_credentials_file=google_credentials,
        google_sheets_token_file=google_token,
        google_sheets_spreadsheet_id=google_spreadsheet_id,
        google_sheets_range=google_range,
        smtp_host=values.get("SMTP_HOST", "").strip(),
        smtp_port=smtp_port,
        smtp_username=values.get("SMTP_USERNAME", "").strip(),
        smtp_password=values.get("SMTP_PASSWORD", ""),
        smtp_from_email=values.get("SMTP_FROM_EMAIL", "").strip(),
        approval_notification_email=values.get("APPROVAL_NOTIFICATION_EMAIL", "").strip(),
        email_notifications_enabled=email_enabled_text == "true",
    )

