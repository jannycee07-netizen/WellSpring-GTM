"""Create connections scoped to the dedicated WellSpring schema."""

from app.core.settings import ConfigurationError, Settings


SCHEMA_NAME = "wellspring_gtm"


def connect(settings: Settings, include_database: bool = True):
    """Connect to MySQL, refusing missing credentials and other schemas."""
    if settings.mysql_database != SCHEMA_NAME:
        raise ConfigurationError("Database access is restricted to wellspring_gtm.")
    if not settings.mysql_user or not settings.mysql_password:
        raise ConfigurationError(
            "Set MYSQL_USER and MYSQL_PASSWORD in the local .env file before connecting."
        )

    import mysql.connector

    options = {
        "host": settings.mysql_host,
        "port": settings.mysql_port,
        "user": settings.mysql_user,
        "password": settings.mysql_password,
        "autocommit": False,
    }
    if include_database:
        options["database"] = SCHEMA_NAME
    return mysql.connector.connect(**options)

