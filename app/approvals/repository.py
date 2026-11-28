"""Persist approval requests and an append-only decision/notification trail."""

import json
from datetime import datetime, timezone

from app.core.settings import Settings
from app.database.connection import SCHEMA_NAME, connect
from app.approvals.models import ApprovalRequest


VALID_ACTIONS = {
    "outreach_send", "hubspot_company_create", "google_sheets_export", "other"
}


class ApprovalRepository:
    def __init__(self, settings: Settings):
        self.settings = settings

    def create(
        self,
        action_type: str,
        target_type: str,
        target_id: str,
        summary: str,
        requested_by: str,
        workflow_execution_id: str | None = None,
        expires_at: datetime | None = None,
    ) -> int:
        if action_type not in VALID_ACTIONS:
            raise ValueError("Unsupported approval action type.")
        target_type = _required(target_type, "target_type", 80)
        target_id = _required(target_id, "target_id", 255)
        summary = _required(summary, "summary", 1000)
        requested_by = _required(requested_by, "requested_by", 255)
        if expires_at and expires_at.tzinfo is None:
            raise ValueError("expires_at must include a timezone.")

        connection = connect(self.settings)
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"INSERT INTO {SCHEMA_NAME}.approval_requests "
                "(workflow_execution_id, action_type, target_type, target_id, summary, "
                "requested_by, expires_at) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    workflow_execution_id,
                    action_type,
                    target_type,
                    target_id,
                    summary,
                    requested_by,
                    expires_at.astimezone(timezone.utc).replace(tzinfo=None) if expires_at else None,
                ),
            )
            approval_id = int(cursor.lastrowid)
            cursor.execute(
                f"INSERT INTO {SCHEMA_NAME}.approval_events "
                "(approval_request_id, event_type, actor, event_message) "
                "VALUES (%s, 'requested', %s, %s)",
                (approval_id, requested_by, "Approval request created."),
            )
            connection.commit()
            return approval_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get(self, approval_id: int) -> ApprovalRequest | None:
        connection = connect(self.settings)
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                f"SELECT id, workflow_execution_id, action_type, target_type, target_id, "
                f"summary, status, requested_by, requested_at, expires_at, decided_by, "
                f"decided_at, decision_reason FROM {SCHEMA_NAME}.approval_requests "
                "WHERE id = %s",
                (approval_id,),
            )
            row = cursor.fetchone()
            return ApprovalRequest(**row) if row else None
        finally:
            connection.close()

    def list_pending(self, limit: int = 100) -> list[ApprovalRequest]:
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500.")
        connection = connect(self.settings)
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                f"SELECT id, workflow_execution_id, action_type, target_type, target_id, "
                f"summary, status, requested_by, requested_at, expires_at, decided_by, "
                f"decided_at, decision_reason FROM {SCHEMA_NAME}.approval_requests "
                "WHERE status = 'pending' AND "
                "(expires_at IS NULL OR expires_at > UTC_TIMESTAMP(6)) "
                "ORDER BY requested_at, id LIMIT %s",
                (limit,),
            )
            return [ApprovalRequest(**row) for row in cursor.fetchall()]
        finally:
            connection.close()

    def decide(
        self,
        approval_id: int,
        decision: str,
        reviewer: str,
        reason: str,
    ) -> ApprovalRequest:
        if decision not in {"approved", "rejected"}:
            raise ValueError("decision must be approved or rejected.")
        reviewer = _required(reviewer, "reviewer", 255)
        reason = _required(reason, "decision reason", 4000)
        connection = connect(self.settings)
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                f"SELECT id, workflow_execution_id, action_type, target_type, target_id, "
                f"summary, status, requested_by, requested_at, expires_at, decided_by, "
                f"decided_at, decision_reason, "
                "(expires_at IS NOT NULL AND expires_at <= UTC_TIMESTAMP(6)) AS is_expired "
                f"FROM {SCHEMA_NAME}.approval_requests WHERE id = %s FOR UPDATE",
                (approval_id,),
            )
            row = cursor.fetchone()
            if row is None:
                raise ValueError(f"Approval request {approval_id} was not found.")
            if row["status"] != "pending":
                raise ValueError("This approval request has already been decided or closed.")
            if row["is_expired"]:
                cursor.execute(
                    f"UPDATE {SCHEMA_NAME}.approval_requests SET status = 'expired', "
                    "decided_at = UTC_TIMESTAMP(6) WHERE id = %s",
                    (approval_id,),
                )
                self._insert_event(cursor, approval_id, "expired", "system", "Approval request expired.")
                connection.commit()
                row["status"] = "expired"
                row["decided_at"] = datetime.now(timezone.utc).replace(tzinfo=None)
                row["is_expired"] = 1
                return ApprovalRequest(**{key: value for key, value in row.items() if key != "is_expired"})

            cursor.execute(
                f"UPDATE {SCHEMA_NAME}.approval_requests SET status = %s, decided_by = %s, "
                "decided_at = UTC_TIMESTAMP(6), decision_reason = %s "
                "WHERE id = %s AND status = 'pending'",
                (decision, reviewer, reason, approval_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("Approval state changed before the decision was saved.")
            self._insert_event(cursor, approval_id, decision, reviewer, reason)
            connection.commit()
            row.update(
                status=decision,
                decided_by=reviewer,
                decided_at=datetime.now(timezone.utc).replace(tzinfo=None),
                decision_reason=reason,
            )
            return ApprovalRequest(**{key: value for key, value in row.items() if key != "is_expired"})
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def cancel(self, approval_id: int, actor: str, reason: str) -> ApprovalRequest:
        actor = _required(actor, "actor", 255)
        reason = _required(reason, "cancellation reason", 4000)
        connection = connect(self.settings)
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                f"SELECT id, workflow_execution_id, action_type, target_type, target_id, "
                f"summary, status, requested_by, requested_at, expires_at, decided_by, "
                f"decided_at, decision_reason FROM {SCHEMA_NAME}.approval_requests "
                "WHERE id = %s FOR UPDATE",
                (approval_id,),
            )
            row = cursor.fetchone()
            if row is None:
                raise ValueError(f"Approval request {approval_id} was not found.")
            if row["status"] != "pending":
                raise ValueError("Only a pending approval request can be cancelled.")
            cursor.execute(
                f"UPDATE {SCHEMA_NAME}.approval_requests SET status = 'cancelled', "
                "decided_by = %s, decided_at = UTC_TIMESTAMP(6), decision_reason = %s "
                "WHERE id = %s AND status = 'pending'",
                (actor, reason, approval_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("Approval state changed before cancellation was saved.")
            self._insert_event(cursor, approval_id, "cancelled", actor, reason)
            connection.commit()
            row.update(
                status="cancelled",
                decided_by=actor,
                decided_at=datetime.now(timezone.utc).replace(tzinfo=None),
                decision_reason=reason,
            )
            return ApprovalRequest(**row)
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def record_notification(self, approval_id: int, success: bool, message: str) -> None:
        connection = connect(self.settings)
        try:
            cursor = connection.cursor()
            self._insert_event(
                cursor,
                approval_id,
                "notification_sent" if success else "notification_failed",
                "system",
                message[:1000],
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def _insert_event(cursor, approval_id: int, event_type: str, actor: str, message: str) -> None:
        cursor.execute(
            f"INSERT INTO {SCHEMA_NAME}.approval_events "
            "(approval_request_id, event_type, actor, event_message, event_data) "
            "VALUES (%s, %s, %s, %s, %s)",
            (approval_id, event_type, actor, message[:1000], json.dumps({"source": "approval_workflow"})),
        )


def _required(value: str, label: str, max_length: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} cannot be empty.")
    value = value.strip()
    if len(value) > max_length:
        raise ValueError(f"{label} cannot exceed {max_length} characters.")
    return value
