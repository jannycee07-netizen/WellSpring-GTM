"""Read-only workflow analytics from the isolated project schema."""

from app.core.settings import Settings
from app.dashboard_data import query_rows
from app.database.connection import SCHEMA_NAME


def execution_status_summary(settings: Settings, days: int = 30) -> list[dict]:
    if not 1 <= days <= 365:
        raise ValueError("days must be between 1 and 365.")
    return query_rows(
        settings,
        f"SELECT status, COUNT(*) AS run_count, "
        f"SUM(records_processed) AS records_processed, "
        f"SUM(operations_succeeded) AS operations_succeeded, "
        f"SUM(operations_failed) AS operations_failed, "
        f"AVG(runtime_seconds) AS average_runtime_seconds "
        f"FROM {SCHEMA_NAME}.workflow_executions "
        "WHERE started_at >= UTC_TIMESTAMP(6) - INTERVAL %s DAY "
        "GROUP BY status ORDER BY status",
        (days,),
    )


def execution_trend(settings: Settings, days: int = 14) -> list[dict]:
    if not 1 <= days <= 90:
        raise ValueError("days must be between 1 and 90.")
    return query_rows(
        settings,
        f"SELECT DATE(started_at) AS run_date, status, COUNT(*) AS run_count "
        f"FROM {SCHEMA_NAME}.workflow_executions "
        "WHERE started_at >= UTC_TIMESTAMP(6) - INTERVAL %s DAY "
        "GROUP BY DATE(started_at), status ORDER BY run_date ASC, status",
        (days,),
    )


def recent_failures(settings: Settings, limit: int = 20) -> list[dict]:
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")
    return query_rows(
        settings,
        f"SELECT execution_id, workflow_name, started_at, completed_at, "
        f"operations_failed, records_processed FROM {SCHEMA_NAME}.workflow_executions "
        "WHERE status = 'failed' ORDER BY completed_at DESC LIMIT %s",
        (limit,),
    )


def active_executions(settings: Settings, limit: int = 20) -> list[dict]:
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")
    return query_rows(
        settings,
        f"SELECT execution_id, workflow_name, agent_name, started_at, "
        f"TIMESTAMPDIFF(SECOND, started_at, UTC_TIMESTAMP(6)) AS running_seconds, "
        f"records_processed FROM {SCHEMA_NAME}.workflow_executions "
        "WHERE status = 'running' ORDER BY started_at ASC LIMIT %s",
        (limit,),
    )


def migration_versions(settings: Settings) -> list[dict]:
    return query_rows(
        settings,
        f"SELECT version, applied_at FROM {SCHEMA_NAME}.schema_migrations "
        "ORDER BY version",
    )
