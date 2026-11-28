# Deployment and access

## Current hosted deployment

The WellSpring Streamlit command centre is deployed on Streamlit Community Cloud:

https://wellspring-gtm-daiysb3zmqy9bd4z77pkk5.streamlit.app/

The app is connected to the dedicated `wellspring_gtm` TiDB Cloud database through TiDB's MySQL-compatible protocol. The app code reads Streamlit secrets at runtime. The actual secret values are private and are not stored in this repository or visible through the GitHub repository connection.

The hosted dashboard is an interactive monitoring interface. It does not run research jobs, send outreach, sync CRM records, or execute n8n workflows simply because the page is open. Approval decisions are stored in the database; they do not themselves execute the proposed external action.

## Local development

From the project folder on Windows, run `.\\run_dashboard.ps1` in PowerShell, or use:

```powershell
.\\.venv\\Scripts\\python.exe -m streamlit run app/dashboard.py --server.address 127.0.0.1 --server.port 8501
```

Open `http://127.0.0.1:8501`. The local development app binds to the loopback address and is not exposed to the local network or public internet. Keep the terminal open while using it. Closing the process, sleeping the laptop, or shutting it down stops the local process.

## Deployment safeguards and remaining work

- Keep database and provider credentials in Streamlit Community Cloud secrets or an ignored local `.env`; never commit them or paste them into chat.
- Rotate any database credential that has previously been exposed in a chat or other untrusted location, then update the Streamlit secret and verify the connection.
- Keep Streamlit's XSRF and CORS protections enabled. Do not expose a local development server to the public internet.
- The deployed dashboard does not establish that Google Sheets, HubSpot, SMTP, or n8n are connected. Each provider requires its own credentials and a successful live health check.
- The current Google Sheets OAuth implementation uses a desktop loopback callback and is not suitable for sign-in from the hosted Streamlit process. A server-compatible OAuth callback or a carefully secured service-account design is still required.
- Ollama running on the user's laptop is not automatically reachable by the hosted app. A deliberate, secured deployment design is needed before hosted workflows can call a local Ollama service.
- n8n workflow exports are templates; an n8n instance, imported workflows, credentials, and runtime checks are still required.
- Email notifications are disabled by default. The SMTP notifier exists, but its credentials and live delivery are unverified and it is not automatically triggered.

Do not describe the entire GTM system as fully operational until the external integrations, scheduled execution, approval-to-action safeguards, monitoring, and recovery paths have been individually tested. The dashboard deployment is live; the rest of the operational dependencies remain subject to the integration audit in [integrations](integrations.md).
