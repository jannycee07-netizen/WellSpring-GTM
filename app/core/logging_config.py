"""Configure consistent application logging."""

import logging


def configure_logging(level: str) -> None:
    """Set a consistent log format without exposing configuration values."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
