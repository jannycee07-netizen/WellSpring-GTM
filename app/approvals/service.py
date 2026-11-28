"""Application service for review decisions; decisions never execute actions."""

from datetime import datetime

from app.approvals.models import ApprovalRequest
from app.approvals.repository import ApprovalRepository


class ApprovalService:
    def __init__(self, approvals: ApprovalRepository):
        self.approvals = approvals

    def request(
        self,
        action_type: str,
        target_type: str,
        target_id: str,
        summary: str,
        requested_by: str,
        workflow_execution_id: str | None = None,
        expires_at: datetime | None = None,
    ) -> ApprovalRequest:
        approval_id = self.approvals.create(
            action_type=action_type,
            target_type=target_type,
            target_id=target_id,
            summary=summary,
            requested_by=requested_by,
            workflow_execution_id=workflow_execution_id,
            expires_at=expires_at,
        )
        result = self.approvals.get(approval_id)
        if result is None:
            raise RuntimeError("The approval request was saved but could not be loaded.")
        return result

    def pending(self, limit: int = 100) -> list[ApprovalRequest]:
        return self.approvals.list_pending(limit)

    def decide(
        self, approval_id: int, decision: str, reviewer: str, reason: str
    ) -> ApprovalRequest:
        """Record a decision only; an approved status does not execute its action."""
        return self.approvals.decide(approval_id, decision, reviewer, reason)

    def cancel(self, approval_id: int, actor: str, reason: str) -> ApprovalRequest:
        return self.approvals.cancel(approval_id, actor, reason)
