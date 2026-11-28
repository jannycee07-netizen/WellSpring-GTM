# Integrations

**Status:** TiDB Cloud is connected and verified through its MySQL-compatible protocol for Stage 3. The local Ollama client passed offline tests and a live chat test with `qwen3:0.6b`. The separate ChatGPT HubSpot connector is available, but this does not authenticate the WellSpring application. Stages 9 and 10 have application adapters; Google OAuth and the WellSpring HubSpot service key are not verified, so neither project API adapter is confirmed live-connected.

| Integration | Intended purpose | Stage | Connection/health status |
|---|---|---:|---|
| TiDB Cloud (MySQL protocol) | Persistent application data and event history | 3 | Connected and verified; scoped to `wellspring_gtm` |
| Ollama | Local model assistance | 4 | Server reachable; client mock-tested; live chat passed with `qwen3:0.6b` |
| Google Sheets | Sourced prospect import and explicitly approved export | 9 | Adapter implemented; account not configured or health-checked |
| HubSpot | Approved company-only sync with domain duplicate checks | 10 | Project adapter implemented; project key not configured or health-checked |
| Email | Informational pending-approval notices | 11 | SMTP notifier implemented with offline tests; disabled by default; credentials and live delivery unverified; no automatic trigger is wired |
| n8n Community Edition | Workflow orchestration | 12–13 | Manual and disabled 15-minute read-only approval queue exports prepared; instance/import/runtime not connected or tested |

Before each integration stage, confirm the actual connected account/tool, access method, owner preference, and plan limits. Do not request credentials in chat. Health checks must attempt a real connection and record results; configuration alone does not mean connected.

## Google Sheets setup

The adapter calls Google's Sheets API v4 using Python's standard library and an OAuth desktop-app flow with PKCE. The official [Python quickstart](https://developers.google.com/workspace/sheets/api/quickstart/python) describes the Google account, Cloud project, and desktop OAuth client setup. Store the downloaded client JSON locally at `secrets/google-oauth-client.json`; do not paste or commit it. Set these values in the ignored local `.env` file:

- `GOOGLE_SHEETS_CREDENTIALS_FILE=secrets/google-oauth-client.json`
- `GOOGLE_SHEETS_TOKEN_FILE=secrets/google-sheets-token.json`
- `GOOGLE_SHEETS_SPREADSHEET_ID=` the ID from the selected spreadsheet URL
- `GOOGLE_SHEETS_RANGE=` a restricted A1 range such as `Prospects!A1:F500`

Install project dependencies with `python -m pip install -r requirements.txt`, then run `python -m app.integrations.google_sheets_status`. That command performs a read-only metadata check and may open the browser for Google sign-in the first time. Only report the integration as connected after that command succeeds. Google says the Sheets API is available at no additional cost within its published usage quotas; the connector does not use a paid enrichment API. See [Sheets API usage limits and pricing](https://developers.google.com/workspace/sheets/api/limits).

**Hosted deployment limitation:** the current OAuth implementation starts a local loopback callback server and opens a browser on the machine running the Python process. That is a local desktop flow, not a usable OAuth callback for the hosted Streamlit Community Cloud process. The hosted app needs a server-compatible OAuth callback or a carefully secured service-account design before Google Sheets can be connected there. Do not upload a desktop OAuth token or client secret to the repository.

For prospect intake, use a header row containing `company_name` and `source_url`; optional columns are `domain`, `website_url`, `industry`, and `country_code`. Pass `GoogleSheetsProspectSource(client)` to the existing `ProspectingEngine` to validate and store source-backed candidates in `wellspring_gtm`. Export calls require `approved=True` and are recorded in the project workflow event log. The approval queue UI is still planned for Stage 11/14; until then this flag must only be set by a human-approved caller, not an unattended workflow.

## HubSpot company sync

The project connector is intentionally company-only and export-only because the CRM system of record and broader field mappings remain undecided. It searches HubSpot by domain before creating; an existing match is reported and left untouched. A create sends only `name`, `domain`, and optional `website`. It does not sync contacts, qualification decisions, inferred details, or overwrite existing records. Each approved single-company attempt is audited in `wellspring_gtm`. The caller must pass `approved=True`; unattended workflows must not do so.

HubSpot's current guidance recommends scoped Service Keys for new in-account system integrations. Create one only after portal onboarding, grant the minimum company read/write permissions, and place it in the ignored local `.env` as `HUBSPOT_ACCESS_TOKEN`. Never paste the key into chat or commit it. Run `python -m app.integrations.hubspot_status` for a read-only company API check. HubSpot recommends Service Keys for scoped in-account integrations and documents the company API at [Service Keys](https://developers.hubspot.com/changelog/service-keys) and [CRM companies](https://developers.hubspot.com/docs/api-reference/crm-companies-v3/guide).

## Email notification behavior

The SMTP notifier is implemented in `app/approvals/notifier.py`. It sends an informational message for a specific approval request only when `EMAIL_NOTIFICATIONS_ENABLED=true`, the SMTP host/sender/recipient are configured, and the request is still pending. It supports implicit TLS on port 465 and STARTTLS on other configured ports. Email cannot approve or reject a request; the operator must use the WellSpring command centre.

The notifier is not currently wired to run automatically when an approval is created, and the dashboard does not send email. SMTP credentials and real delivery have not been verified. The feature remains disabled by default. Configure secrets only in the hosting provider's secret manager or ignored local environment, then perform an explicitly approved test delivery before enabling any production notification flow.

## Connection audit — 28 November 2026

This audit distinguishes ChatGPT account connectors from credentials used by the WellSpring application. A connector being available inside ChatGPT does not connect the Python application.

- **Google Sheets:** the WellSpring adapter and read-only health-check command exist. The repository does not contain the OAuth client, token, spreadsheet ID, or range; live access remains unverified. The desktop loopback OAuth flow is not suitable for the hosted Streamlit process. No live Sheets API check has been completed.
- **HubSpot:** the separate ChatGPT HubSpot connector can read and write COMPANY, CONTACT, and DEAL object types, but the connected portal reports that onboarding is incomplete. The WellSpring application's own `HUBSPOT_ACCESS_TOKEN` remains unverified and its API health check has not been run.
- **Email:** an SMTP approval notifier exists and has offline coverage. The feature is disabled by default, is not automatically triggered by approval creation or the dashboard, and no SMTP connection or delivery test has been verified. Gmail connected to ChatGPT is separate from WellSpring SMTP.
- **n8n:** the repository contains two inactive workflow exports. No connected n8n instance, imported workflow, credential, or execution has been verified.
- **TiDB Cloud and Ollama:** prior project checks record the TiDB connection and Ollama live chat test as successful. This audit did not repeat those tests. The application retains `MYSQL_*` setting names and `mysql-connector-python` because TiDB speaks the MySQL protocol; this does not mean the project should be pointed back to a separate MySQL server.

The private Streamlit deployment secrets and the user's local `.env`/OAuth token files are not accessible through the GitHub repository connection. Therefore no claim is made that credentials are present there. Complete each provider's read-only health check from the environment where WellSpring runs before marking it live. Do not place secrets in GitHub or chat.
