"""Optional SMTP notices for pending approvals; email cannot approve requests."""

from email.message import EmailMessage
from email.utils import parseaddr
import smtplib
import ssl

from app.approvals.repository import ApprovalRepository
from app.core.settings import Settings


class ApprovalNotificationError(RuntimeError):
    """Raised when an optional pending-approval notice cannot be sent."""


class SmtpApprovalNotifier:
    def __init__(self, settings: Settings, approvals: ApprovalRepository):
        self.settings = settings
        self.approvals = approvals

    def send_pending_notice(self, approval_id: int) -> None:
        """Send an informational pending notice only when explicitly configured."""
        if not self.settings.email_notifications_enabled:
            raise ApprovalNotificationError("Email notifications are disabled.")
        host = self.settings.smtp_host
        sender = self.settings.smtp_from_email
        recipient = self.settings.approval_notification_email
        if not host or not _valid_email(sender) or not _valid_email(recipient):
            raise ApprovalNotificationError(
                "Set SMTP_HOST, SMTP_FROM_EMAIL, and APPROVAL_NOTIFICATION_EMAIL first."
            )
        if bool(self.settings.smtp_username) != bool(self.settings.smtp_password):
            raise ApprovalNotificationError(
                "Configure both SMTP_USERNAME and SMTP_PASSWORD, or leave both blank."
            )

        approval = self.approvals.get(approval_id)
        if approval is None or approval.status != "pending":
            raise ApprovalNotificationError("Only a pending approval can be notified.")

        message = EmailMessage()
        message["Subject"] = f"WellSpring review needed: {approval.action_type}"
        message["From"] = sender
        message["To"] = recipient
        message.set_content(
            "A WellSpring action is waiting for your review.\n\n"
            f"Request: {approval.summary}\n"
            f"Target: {approval.target_type} {approval.target_id}\n"
            f"Requested by: {approval.requested_by}\n\n"
            "This email is only a notification. Review and decide in the WellSpring "
            "command centre. Replying to this email does not approve the action."
        )
        try:
            if self.settings.smtp_port == 465:
                with smtplib.SMTP_SSL(
                    host, self.settings.smtp_port, context=ssl.create_default_context(), timeout=20
                ) as server:
                    self._login(server)
                    server.send_message(message)
            else:
                with smtplib.SMTP(host, self.settings.smtp_port, timeout=20) as server:
                    server.ehlo()
                    server.starttls(context=ssl.create_default_context())
                    server.ehlo()
                    self._login(server)
                    server.send_message(message)
        except (OSError, smtplib.SMTPException) as error:
            self.approvals.record_notification(
                approval_id, False, "SMTP notification failed; see application logs."
            )
            raise ApprovalNotificationError("The pending-review email could not be sent.") from error

        self.approvals.record_notification(
            approval_id, True, "Pending-review notification sent by configured SMTP."
        )

    def _login(self, server: smtplib.SMTP) -> None:
        if self.settings.smtp_username:
            server.login(self.settings.smtp_username, self.settings.smtp_password)


def _valid_email(value: str) -> bool:
    _, address = parseaddr(value)
    return bool(address and address == value.strip() and "@" in address)
