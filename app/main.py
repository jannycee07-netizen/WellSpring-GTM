"""Application entry point for the Stage 2 foundation."""

import logging

from app.core.logging_config import configure_logging
from app.core.settings import ConfigurationError, load_settings


def main() -> int:
    """Validate settings and report that the application foundation starts."""
    try:
        settings = load_settings()
    except ConfigurationError as error:
        print(f"Configuration error: {error}")
        return 2

    configure_logging(settings.app_log_level)
    logging.getLogger(__name__).info(
        "Application foundation started (environment=%s).", settings.app_env
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
