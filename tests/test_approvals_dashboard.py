"""Offline safeguards for approvals, notifications, and dashboard reads."""

from datetime import datetime
import unittest
from unittest.mock import Mock, patch

from app.approvals.models import ApprovalRequest
from app.approvals.notifier import ApprovalNotificationError, SmtpApprovalNotifier
from app.approvals.service import ApprovalService
from app.core.settings import load_settings
from app.dashboard_data import query_rows


def pending_approval():
    return ApprovalRequest(
        id=12,
        workflow_execution_id=None,
        action_type="hubspot_company_create",
        target_type="company",
        target_id="example.com",
        summary="Review Example Ltd",
        status="pending",
        requested_by="operator",
        requested_at=datetime(2026, 1, 1),
    )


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

    def test_configured_notice_sends_only_an_informational_pending_email(self):
        settings = load_settings({
            "EMAIL_NOTIFICATIONS_ENABLED": "true",
            "SMTP_HOST": "smtp.example.test",
            "SMTP_PORT": "587",
            "SMTP_FROM_EMAIL": "wellspring@example.test",
            "APPROVAL_NOTIFICATION_EMAIL": "reviewer@example.test",
            "SMTP_USERNAME": "smtp-user",
            "SMTP_PASSWORD": "smtp-password",
        })
        repository = Mock()
        repository.get.return_value = pending_approval()
        server = Mock()
        server.__enter__ = Mock(return_value=server)
        server.__exit__ = Mock(return_value=False)

        with patch("app.approvals.notifier.smtplib.SMTP", return_value=server) as smtp:
            SmtpApprovalNotifier(settings, repository).send_pending_notice(12)

        smtp.assert_called_once_with("smtp.example.test", 587, timeout=20)
        server.starttls.assert_called_once()
        server.login.assert_called_once_with("smtp-user", "smtp-password")
        server.send_message.assert_called_once()
        sent_message = server.send_message.call_args.args[0]
        self.assertEqual(sent_message["To"], "reviewer@example.test")
        self.assertIn("notification", sent_message.get_content().lower())
        self.assertIn("does not approve", sent_message.get_content().lower())
        repository.record_notification.assert_called_once_with(
            12, True, "Pending-review notification sent by configured SMTP."
        )

    def test_non_pending_request_is_not_sent(self):
        settings = load_settings({
            "EMAIL_NOTIFICATIONS_ENABLED": "true",
            "SMTP_HOST": "smtp.example.test",
            "SMTP_FROM_EMAIL": "wellspring@example.test",
            "APPROVAL_NOTIFICATION_EMAIL": "reviewer@example.test",
        })
        repository = Mock()
        closed_request = pending_approval()
        repository.get.return_value = ApprovalRequest(
            **{**closed_request.__dict__, "status": "approved"}
        )

        with patch("app.approvals.notifier.smtplib.SMTP") as smtp, self.assertRaisesRegex(
            ApprovalNotificationError, "Only a pending"
        ):
            SmtpApprovalNotifier(settings, repository).send_pending_notice(12)

        smtp.assert_not_called()
        repository.record_notification.assert_not_called()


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
