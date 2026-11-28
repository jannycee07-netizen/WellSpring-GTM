# Deployment and access

## Current local setup

The project is prepared for local use on Jane's Windows laptop. From the project folder, run `.\run_dashboard.ps1` in PowerShell, or use:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/dashboard.py --server.address 127.0.0.1 --server.port 8501
```

Open `http://127.0.0.1:8501`. The app binds to the loopback address so it is not exposed to the local network or public internet. Keep the terminal open while using it. Closing the process, sleeping the laptop, or shutting it down stops the dashboard. It is not a 24/7 service.

The current Streamlit configuration disables anonymous usage telemetry. Keep Streamlit's XSRF protection and CORS protections enabled. App secrets stay in the ignored project `.env`; never put real values in documentation, workflow exports, screenshots, or source control. The app connection layer refuses database names other than `wellspring_gtm`.

## Remote access status

Remote access is not configured. Do not bind Streamlit to `0.0.0.0`, open a router/firewall port, or publish this project to a public hosting account. Remote use requires an approved host, authentication and authorization design, TLS, restricted database access, secret storage, backups, monitoring, budget confirmation, and a decision about where company data may be stored. Those choices must be completed before changing the localhost-only setting.

No hosting account, GitHub repository, domain, paid service, or public deployment was created or changed in Stage 17. Google Sheets, HubSpot, SMTP, and n8n still need their own setup before a deployed instance can connect them.
