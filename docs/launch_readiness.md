# WellSpring launch readiness

## Current assessment

The local application foundation, database, research/prospecting components, qualification review model, outreach drafts, approval queue, local dashboard, and local workflow exports are implemented. The dashboard is available on the laptop at `http://127.0.0.1:8501` when Streamlit and MySQL are running.

This is **not yet ready for a live customer acquisition launch**. The current project database has no company, research, draft, workflow, or approval records. Google Sheets OAuth and spreadsheet details are not configured. HubSpot portal onboarding and the project API token are not configured. n8n workflow exports are not imported or running. SMTP notifications are disabled. The dashboard is local-only; no remote hosting or login has been set up. No CRM writes or emails have been sent.

## Required before live operation

- Connect the Google Sheets account and confirm the exact spreadsheet and tab to use.
- Complete HubSpot portal onboarding and configure a minimum-scope project token; confirm company field behavior and deduplication policy.
- Install or connect n8n Community Edition, import the read-only workflow, and validate it against `wellspring_gtm` before enabling a schedule.
- Confirm whether SMTP notices are desired and identify the exact recipient and provider settings before enabling them.
- Resolve owner decisions recorded in the business plan: qualification weights/thresholds, CRM system of record, outreach channels, service details, and any segmentation rules.
- Populate a small, source-verified Nigerian company sample from permitted public sources. Do not invent leads or contact information.
- Review real data in the Streamlit dashboard and complete a human-controlled end-to-end run before authorizing any CRM write or outreach.
- Decide where the system should run and how Jane will authenticate before enabling remote access.
- Record a real walkthrough only after the live flow succeeds; label each integration as live, mocked, or pending.

## Free operation constraints

The current plan uses local Python, MySQL, Ollama, Streamlit, and n8n Community Edition. Free-tier limits, laptop uptime, source terms, and provider rate limits still apply. No paid API or provider is configured. Local operation stops when the laptop sleeps or the required services stop.

## Portfolio timing

WellSpring is a separate operating product being built for the company's launch. Prepare portfolio material only after the real tools are connected and the live dashboard/research demonstration works, as Jane directed.
