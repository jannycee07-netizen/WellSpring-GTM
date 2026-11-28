# Monitoring and approvals

## Where to monitor the operation

The deployed WellSpring Streamlit command centre is available at the owner's configured Streamlit Community Cloud URL. It reads records from the dedicated `wellspring_gtm` TiDB Cloud database through the MySQL-compatible protocol. The dashboard displays companies, research, qualification reviews, drafts, approvals, workflow executions, and event history. It refreshes when opened or when the user selects Refresh; there is no background refresh. The repository also supports local Streamlit execution for development.

Stage 16 adds execution summaries, a 14-day run trend, failed and active execution lists, and migration history. See [Analytics and recovery](analytics_recovery.md) for the manual recovery process. No automatic retry/replay is enabled.

## Where approvals happen

The Stage 11 approval queue and audit trail are implemented. Requests can be listed, approved, rejected, cancelled, or expired, and every decision is recorded in `wellspring_gtm`. The dashboard's Approvals tab requires the reviewer's name and a reason. Approving a request records the decision only; it does not execute outreach or make a CRM change.

An optional SMTP notifier is implemented in `app/approvals/notifier.py`. It can send an informational email for a specific pending request when explicitly enabled and configured. It has offline tests, but no live SMTP connection or delivery has been verified. It is not currently called automatically when a request is created, and the dashboard does not send email. Email has no approve/reject link or reply action; a reviewer must make the decision in the WellSpring command centre. Gmail connected to ChatGPT is separate from the application's SMTP configuration.

## Current safeguards

- Stages 5–8 prepare and store research, qualification evidence, and unsent outreach drafts.
- Stage 7 records a human-selected qualification outcome; it does not calculate a score or qualify automatically.
- Stage 8 leaves the outreach channel unset and stores a draft-only status. It has no sending behavior.
- External account connections, CRM writes, and outbound messages remain gated until their integration and human approval workflow are implemented and configured.

## Planned operator flow

1. Monitor research and workflow progress in the Streamlit command centre.
2. Review the cited company evidence and select the qualification outcome.
3. Review a draft and its source-backed personalization.
4. Approve or reject the proposed action in the command centre.
5. A later workflow may perform an approved action only after its own safeguards and configuration are in place; the Stage 11 decision service itself never performs the action. Email can only notify about pending review when SMTP is explicitly enabled and a caller invokes the notifier.
