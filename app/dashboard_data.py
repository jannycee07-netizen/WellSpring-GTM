"""Read-only dashboard queries restricted to the WellSpring project schema."""

from app.core.settings import Settings
from app.database.connection import SCHEMA_NAME, connect


def query_rows(settings: Settings, sql: str, params: tuple = ()) -> list[dict]:
    """Execute a dashboard SELECT against the guarded project connection."""
    normalized = sql.lstrip().upper()
    if not normalized.startswith("SELECT") or ";" in sql.rstrip().rstrip(";"):
        raise ValueError("Dashboard data access only accepts a single SELECT statement.")
    connection = connect(settings)
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(sql, params)
        return cursor.fetchall()
    finally:
        connection.close()


def overview(settings: Settings) -> dict[str, int]:
    tables = {
        "companies": "companies",
        "research": "research_records",
        "reviews": "qualification_reviews",
        "drafts": "outreach_drafts",
        "pending_approvals": "approval_requests",
        "workflows": "workflow_executions",
    }
    result: dict[str, int] = {}
    for label, table in tables.items():
        condition = " WHERE status = 'pending'" if label == "pending_approvals" else ""
        rows = query_rows(settings, f"SELECT COUNT(*) AS total FROM {SCHEMA_NAME}.{table}{condition}")
        result[label] = int(rows[0]["total"])
    return result


def recent_executions(settings: Settings, limit: int = 10) -> list[dict]:
    return query_rows(
        settings,
        f"SELECT execution_id, workflow_name, agent_name, started_at, completed_at, "
        f"runtime_seconds, status, records_processed, operations_succeeded, "
        f"operations_failed, approval_status FROM {SCHEMA_NAME}.workflow_executions "
        "ORDER BY started_at DESC LIMIT %s",
        (limit,),
    )


def recent_companies(settings: Settings, limit: int = 20) -> list[dict]:
    return query_rows(
        settings,
        f"SELECT id, company_name, domain, industry, country_code, employee_count, "
        f"source_url, created_at FROM {SCHEMA_NAME}.companies "
        "ORDER BY created_at DESC LIMIT %s",
        (limit,),
    )


def recent_research(settings: Settings, limit: int = 20) -> list[dict]:
    return query_rows(
        settings,
        f"SELECT r.id, c.company_name, r.subject, r.finding, r.source_url, "
        f"r.confidence, r.collected_at FROM {SCHEMA_NAME}.research_records r "
        f"JOIN {SCHEMA_NAME}.companies c ON c.id = r.company_id "
        "ORDER BY r.collected_at DESC LIMIT %s",
        (limit,),
    )


def recent_reviews(settings: Settings, limit: int = 20) -> list[dict]:
    return query_rows(
        settings,
        f"SELECT q.id, c.company_name, q.outcome, q.reviewer, q.rationale, q.reviewed_at "
        f"FROM {SCHEMA_NAME}.qualification_reviews q "
        f"JOIN {SCHEMA_NAME}.companies c ON c.id = q.company_id "
        "ORDER BY q.reviewed_at DESC LIMIT %s",
        (limit,),
    )


def recent_drafts(settings: Settings, limit: int = 20) -> list[dict]:
    return query_rows(
        settings,
        f"SELECT d.id, c.company_name, d.channel, d.subject, d.status, d.created_at "
        f"FROM {SCHEMA_NAME}.outreach_drafts d "
        f"JOIN {SCHEMA_NAME}.companies c ON c.id = d.company_id "
        "ORDER BY d.created_at DESC LIMIT %s",
        (limit,),
    )


def recent_events(settings: Settings, limit: int = 20) -> list[dict]:
    return query_rows(
        settings,
        f"SELECT e.event_id, w.workflow_name, e.event_type, e.event_message, e.occurred_at "
        f"FROM {SCHEMA_NAME}.execution_events e "
        f"JOIN {SCHEMA_NAME}.workflow_executions w ON w.execution_id = e.execution_id "
        "ORDER BY e.occurred_at DESC LIMIT %s",
        (limit,),
    )


def recent_approval_events(settings: Settings, limit: int = 50) -> list[dict]:
    return query_rows(
        settings,
        f"SELECT e.id AS event_id, e.approval_request_id, r.action_type, e.event_type, "
        f"e.actor, e.event_message, e.occurred_at "
        f"FROM {SCHEMA_NAME}.approval_events e "
        f"JOIN {SCHEMA_NAME}.approval_requests r ON r.id = e.approval_request_id "
        "ORDER BY e.occurred_at DESC LIMIT %s",
        (limit,),
    )
