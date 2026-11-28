"""Offline safeguards for approvals, notifications, and dashboard reads."""

from datetime import datetime
import unittest
from unittest.mock import Mock, patch

from app.approvals.models import ApprovalRequest
from app.approvals.notifier import ApprovalNotificationError, SmtpApprovalNotifier
from app.approvals.service import ApprovalService
from app.core.settings import load_settings
from app.dashboard_data import query_rows


class ApprovalServiceTests(unittest.TestCase):
    def test_decision_records_only_and_never_invokes_an_action(self):
        repository = Mock()
        saved = ApprovalRequest(
            id=4,
            workflow_execution_id=None,
            action_type="hubspot_company_create",
            target_type="company",
            target_id="example.com",
            summary="Add Example Ltd",
            status="approved",
            requested_by="operator",
            requested_at=datetime(2026, 1, 1),
        )
        repository.decide.return_value = saved

        result = ApprovalService(repository).decide(4, "approved", "reviewer", "Looks correct")

        self.assertEqual(result.status, "approved")
        repository.decide.assert_called_once_with(4, "approved", "reviewer", "Looks correct")


class ApprovalNotifierTests(unittest.TestCase):
    def test_default_configuration_blocks_email_before_database_or_smtp_access(self):
        repository = Mock()
        notifier = SmtpApprovalNotifier(load_settings({}), repository)

        with patch("app.approvals.notifier.smtplib.SMTP") as smtp, self.assertRaisesRegex(
            ApprovalNotificationError, "disabled"
        ):
            notifier.send_pending_notice(12)

        repository.get.assert_not_called()
        smtp.assert_not_called()


class DashboardReadOnlyTests(unittest.TestCase):
    def test_non_select_statement_is_rejected_before_connecting(self):
        with patch("app.dashboard_data.connect") as connect:
            with self.assertRaisesRegex(ValueError, "only accepts"):
                query_rows(load_settings({}), "DELETE FROM wellspring_gtm.companies")
        connect.assert_not_called()

    def test_single_read_query_returns_rows_and_closes_connection(self):
        cursor = Mock()
        cursor.fetchall.return_value = [{"total": 3}]
        connection = Mock()
        connection.cursor.return_value = cursor
        with patch("app.dashboard_data.connect", return_value=connection) as connect:
            rows = query_rows(
                load_settings({}),
                "SELECT COUNT(*) AS total FROM wellspring_gtm.companies",
            )

        self.assertEqual(rows, [{"total": 3}])
        connect.assert_called_once()
        cursor.execute.assert_called_once_with(
            "SELECT COUNT(*) AS total FROM wellspring_gtm.companies", ()
        )
        connection.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
