"""Approval request records and supported action types."""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal


ApprovalAction = Literal[
    "outreach_send", "hubspot_company_create", "google_sheets_export", "other"
]
ApprovalStatus = Literal["pending", "approved", "rejected", "cancelled", "expired"]


@dataclass(frozen=True)
class ApprovalRequest:
    id: int
    workflow_execution_id: str | None
    action_type: ApprovalAction
    target_type: str
    target_id: str
    summary: str
    status: ApprovalStatus
    requested_by: str
    requested_at: datetime
    expires_at: datetime | None = None
    decided_by: str | None = None
    decided_at: datetime | None = None
    decision_reason: str | None = None
