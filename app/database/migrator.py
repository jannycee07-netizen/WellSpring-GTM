"""Safely create and migrate only the dedicated WellSpring schema."""

from pathlib import Path

from app.core.settings import Settings
from app.database.connection import SCHEMA_NAME, connect


MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def apply_migrations(settings: Settings) -> list[str]:
    """Create the project schema and apply unapplied numbered SQL files."""
    applied_versions = _prepare_schema(settings)
    for migration_path in sorted(MIGRATIONS_DIR.glob("[0-9]*.sql")):
        version = migration_path.stem
        if version not in applied_versions:
            _apply_migration(settings, version, migration_path)
            applied_versions.add(version)
    return sorted(applied_versions)


def _prepare_schema(settings: Settings) -> set[str]:
    connection = connect(settings, include_database=False)
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name = %s",
            (SCHEMA_NAME,),
        )
        schema_exists = cursor.fetchone()[0] == 1
        if schema_exists:
            cursor.execute(
                "SELECT COUNT(*) FROM information_schema.tables "
                "WHERE table_schema = %s AND table_name = 'schema_migrations'",
                (SCHEMA_NAME,),
            )
            has_migration_history = cursor.fetchone()[0] == 1
            if not has_migration_history:
                cursor.execute(
                    "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = %s",
                    (SCHEMA_NAME,),
                )
                if cursor.fetchone()[0]:
                    raise RuntimeError(
                        "The dedicated schema has tables but no project migration "
                        "history. No changes were made."
                    )
                return set()
            cursor.execute(f"SELECT version FROM {SCHEMA_NAME}.schema_migrations")
            applied_versions = {row[0] for row in cursor.fetchall()}
            return applied_versions

        cursor.execute(
            f"CREATE DATABASE {SCHEMA_NAME} CHARACTER SET utf8mb4 "
            "COLLATE utf8mb4_0900_ai_ci"
        )
        connection.commit()
        return set()
    finally:
        connection.close()


def _apply_migration(settings: Settings, version: str, migration_path: Path) -> None:
    statements = [
        statement.strip()
        for statement in migration_path.read_text(encoding="utf-8").split(";")
        if statement.strip()
    ]
    connection = connect(settings)
    try:
        cursor = connection.cursor()
        for statement in statements:
            cursor.execute(statement)
        cursor.execute(
            f"INSERT INTO {SCHEMA_NAME}.schema_migrations (version) VALUES (%s)",
            (version,),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
