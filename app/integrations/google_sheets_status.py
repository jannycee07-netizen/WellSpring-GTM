"""Attempt a real read-only Google Sheets metadata health check."""

from app.core.settings import ConfigurationError, load_settings
from app.integrations.google_sheets import GoogleSheetsClient, GoogleSheetsError


def main() -> int:
    try:
        health = GoogleSheetsClient(load_settings()).health_check()
    except (ConfigurationError, GoogleSheetsError) as error:
        print(f"Google Sheets: not connected ({error})")
        return 1

    print(f"Google Sheets: connected to {health.title}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
