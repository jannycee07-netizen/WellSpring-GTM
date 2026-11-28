# Setup Guide

**Current state (28 November 2026):** The WellSpring command centre is deployed on Streamlit Community Cloud and reads the dedicated `wellspring_gtm` database hosted on TiDB Cloud through TiDB's MySQL-compatible protocol. The database schema includes the original six foundation tables and the six Stage 11 approval/qualification tables. The dashboard is live; this does not mean every external integration or background workflow is connected.

## Services and where they run

| Component | Current location | Verified status and boundary |
|---|---|---|
| Streamlit command centre | Streamlit Community Cloud | Deployed and loading the dashboard |
| Application database | TiDB Cloud, database `wellspring_gtm` | Connection previously verified; app uses the MySQL protocol and `mysql-connector-python` |
| Ollama | Owner's Windows computer | Ollama 0.40.18 and `qwen3:0.6b` were installed; a local live chat check passed |
| Google Sheets | Google account / Sheets API | Adapter exists; project OAuth is not verified. The current desktop OAuth callback cannot complete from the hosted Streamlit process |
| HubSpot | HubSpot account | Project adapter exists; its own service key and live API access are not verified |
| SMTP email | Mail provider | Notifier exists and has offline tests; disabled by default; live delivery is unverified |
| n8n | Not connected | Workflow JSON templates exist but are inactive and have not been imported or executed |

## Important distinction: local Ollama and hosted dashboard

Ollama is installed and running locally on the owner's computer. The hosted Streamlit app runs on a separate cloud service and cannot reach `127.0.0.1` on the owner's computer. The local Ollama installation can be used by a local WellSpring process; connecting cloud-hosted workflows to it requires a deliberate, secured network/deployment design. Do not expose the local Ollama port publicly as a shortcut.

## Database scope

The application is restricted to the `wellspring_gtm` database. TiDB Cloud speaks the MySQL protocol, which is why the application retains `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, and the `mysql-connector-python` driver. These names do not mean the application should be pointed to a separate local MySQL server.

The schema currently includes:
- Foundation: `schema_migrations`, `companies`, `contacts`, `research_records`, `workflow_executions`, `execution_events`.
- Qualification and approval: `qualification_reviews`, `qualification_assessments`, `qualification_evidence`, `outreach_drafts`, `approval_requests`, `approval_events`.

Do not drop or recreate these tables as part of routine troubleshooting. Keep database credentials in Streamlit Community Cloud secrets or an ignored local `.env`; never commit them or paste them into chat. Rotate any database password previously exposed in chat, then update the hosting secret and verify the connection.

## Optional local development

The deployed dashboard does not require the owner to run Codex or a local terminal. If local development is needed later, the repository includes `run_dashboard.ps1` for Windows. Local execution requires the project dependencies and a correctly configured local `.env`; it is separate from the hosted deployment.

Ollama's local status can be checked from the same computer where Ollama is installed. The application settings use `OLLAMA_BASE_URL` (default `http://127.0.0.1:11434`), `OLLAMA_MODEL` (the exact installed model name), and `OLLAMA_TIMEOUT_SECONDS` (default 60). The Ollama client does not download models.

## Integration verification rules

- A setting or adapter in the repository is not proof of a live connection.
- Google Sheets requires a hosting-compatible authentication design and a successful read-only metadata check. Do not commit OAuth client files or tokens.
- HubSpot requires the WellSpring application's own scoped project key and a successful read-only company API check. A separate ChatGPT HubSpot connection does not authenticate WellSpring.
- SMTP must remain disabled until credentials are configured and an explicitly approved test delivery succeeds. Email is informational only and cannot approve an action.
- n8n templates require an actual n8n instance, imported workflows, TiDB credentials with TLS, and runtime checks. Keep workflows inactive until reviewed.
- Opening the dashboard only reads and displays persisted data. It does not automatically research companies, send outreach, sync CRM records, send emails, or run n8n workflows.

See [Integrations](integrations.md), [Deployment and access](deployment_and_access.md), and [Monitoring and approvals](monitoring_and_approvals.md) for the current operational boundaries.
