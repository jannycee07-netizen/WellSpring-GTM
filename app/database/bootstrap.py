"""Provision the one project schema and its schema-scoped local user."""

from getpass import getpass
import secrets
from pathlib import Path

from app.core.settings import ConfigurationError, Settings
from app.database.connection import SCHEMA_NAME
from app.database.migrator import apply_migrations


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"


def provision_local_database() -> list[str]:
    """Create the isolated project schema and run its initial migrations."""
    if ENV_FILE.exists():
        raise ConfigurationError(
            "A local .env file already exists. It was left unchanged; review it before setup."
        )

    import mysql.connector

    host = "127.0.0.1"
    username = input("MySQL administrator username [root]: ").strip() or "root"
    password = getpass("MySQL administrator password (input hidden): ")
    admin_connection = mysql.connector.connect(
        host=host,
        port=3306,
        user=username,
        password=password,
        autocommit=False,
    )
    try:
        cursor = admin_connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name = %s",
            (SCHEMA_NAME,),
        )
        if cursor.fetchone()[0]:
            raise ConfigurationError(
                "The wellspring_gtm schema already exists. No database changes were made."
            )

        app_username = f"wellspring_app_{secrets.token_hex(4)}"
        app_password = secrets.token_urlsafe(32)
        cursor.execute(
            f"CREATE DATABASE {SCHEMA_NAME} CHARACTER SET utf8mb4 "
            "COLLATE utf8mb4_0900_ai_ci"
        )
        cursor.execute(
            f"CREATE USER '{app_username}'@'127.0.0.1' IDENTIFIED BY %s",
            (app_password,),
        )
        cursor.execute(
            f"GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES "
            f"ON {SCHEMA_NAME}.* TO '{app_username}'@'127.0.0.1'"
        )
        admin_connection.commit()
    except Exception:
        admin_connection.rollback()
        raise
    finally:
        admin_connection.close()

    _write_app_environment(host, app_username, app_password)
    settings = Settings(
        app_env="development",
        app_log_level="INFO",
        mysql_host=host,
        mysql_port=3306,
        mysql_database=SCHEMA_NAME,
        mysql_user=app_username,
        mysql_password=app_password,
    )
    return apply_migrations(settings)


def _write_app_environment(host: str, username: str, password: str) -> None:
    values = (
        "APP_ENV=development\n"
        "APP_LOG_LEVEL=INFO\n"
        f"MYSQL_HOST={host}\n"
        "MYSQL_PORT=3306\n"
        f"MYSQL_DATABASE={SCHEMA_NAME}\n"
        f"MYSQL_USER={username}\n"
        f"MYSQL_PASSWORD={password}\n"
    )
    ENV_FILE.write_text(values, encoding="utf-8")


def main() -> int:
    try:
        versions = provision_local_database()
    except Exception as error:
        if isinstance(error, ConfigurationError):
            print(f"Database setup stopped: {error}")
        else:
            print(
                f"Database setup failed ({type(error).__name__}). "
                "Sensitive connection details were not displayed."
            )
        return 1

    print(f"Project database is ready. Applied migrations: {', '.join(versions)}")
    print("Only the wellspring_gtm schema was created; admin credentials were not saved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
