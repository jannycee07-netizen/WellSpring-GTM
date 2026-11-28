"""Persist workflow execution summaries and their event history."""

from datetime import datetime, timezone
import json
from uuid import uuid4

from app.core.settings import Settings
from app.database.connection import SCHEMA_NAME, connect


class EventRepository:
    """Store execution lifecycle data in the dedicated project schema."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def start_execution(self, workflow_name: str, agent_name: str | None = None) -> str:
        execution_id = str(uuid4())
        connection = connect(self.settings)
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"INSERT INTO {SCHEMA_NAME}.workflow_executions "
                "(execution_id, workflow_name, agent_name, started_at, status) "
                "VALUES (%s, %s, %s, %s, 'running')",
                (
                    execution_id,
                    workflow_name,
                    agent_name,
                    datetime.now(timezone.utc).replace(tzinfo=None),
                ),
            )
            connection.commit()
            return execution_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def record_event(
        self,
        execution_id: str,
        event_type: str,
        event_message: str,
        event_data: dict | None = None,
    ) -> None:
        connection = connect(self.settings)
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"INSERT INTO {SCHEMA_NAME}.execution_events "
                "(execution_id, event_type, event_message, event_data) "
                "VALUES (%s, %s, %s, %s)",
                (
                    execution_id,
                    event_type,
                    event_message,
                    json.dumps(event_data) if event_data is not None else None,
                ),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def finish_execution(
        self,
        execution_id: str,
        status: str,
        records_processed: int = 0,
        operations_succeeded: int = 0,
        operations_failed: int = 0,
        approval_status: str = "not_required",
        error_details: str | None = None,
    ) -> None:
        connection = connect(self.settings)
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"UPDATE {SCHEMA_NAME}.workflow_executions SET "
                "completed_at = UTC_TIMESTAMP(6), "
                "runtime_seconds = TIMESTAMPDIFF(MICROSECOND, started_at, UTC_TIMESTAMP(6)) / 1000000, "
                "status = %s, records_processed = %s, operations_succeeded = %s, "
                "operations_failed = %s, approval_status = %s, error_details = %s "
                "WHERE execution_id = %s AND status = 'running'",
                (
                    status,
                    records_processed,
                    operations_succeeded,
                    operations_failed,
                    approval_status,
                    error_details,
                    execution_id,
                ),
            )
            if cursor.rowcount != 1:
                raise ValueError("Execution was not found or was already completed.")
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
