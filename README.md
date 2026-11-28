# WellSpring GTM Intelligence & Automation Agent

## Goal

Build a maintainable GTM operations system that supports structured account research, prospecting, qualification, workflow automation, CRM operations, and performance visibility while retaining appropriate human oversight.

## Status

Stages 1–18 have local implementations or prepared handoff materials. Stage 5 provides a free standard-library public website adapter; Stage 6 provides sourced CSV and Google Sheets prospect intake. Stage 7 records human-reviewed evidence without numerical scoring or automatic verdicts. Stage 8 creates channel-neutral drafts that remain unsent. Stage 9 adds a standard-library Google Sheets adapter with sourced candidate import and explicitly approved export. Stage 10 adds a company-only HubSpot sync that checks for existing domains and never overwrites existing companies. Stage 11 adds an approval queue and audit trail; approval records a decision only and does not run an external action. An optional SMTP approval notifier is implemented and covered by offline tests, but is disabled by default, is not automatically triggered, and has not been tested against a live SMTP account. Stages 12–13 provide inactive n8n JSON exports to read pending approvals manually or every 15 minutes. Neither is imported or runtime-tested because no n8n instance is connected; the schedule must be published and requires a running n8n instance. Stage 14 adds the Streamlit command centre with database monitoring and an audited approval form. The current app is deployed on Streamlit Community Cloud at https://wellspring-gtm-daiysb3zmqy9bd4z77pkk5.streamlit.app/ and reads the dedicated TiDB Cloud database through its MySQL-compatible protocol. Stage 15 passed 36 offline tests and loaded the dashboard against the project schema. Stage 16 adds read-only run analytics and manual recovery guidance; automatic replay is disabled. Stage 17 deployment is live for the dashboard, while external integration credentials and production operations still require separate verification. Stage 18 includes launch-readiness and video-demo guides; actual go-live and recording depend on real integrations. Google OAuth and the project's HubSpot service key are not configured, so neither project API integration is live-connected. The HubSpot portal onboarding is incomplete. The finished system remains intended to connect tools, support live research, provide a live dashboard, and enable a video walkthrough. WellSpring Health & Wellness sells B2B corporate health education and workplace wellness programmes. The separate GTM operating system is being built for launch, not as a portfolio project; it can be added to the portfolio after completion. The initial ICP is Nigerian corporate organisations with approximately 50–500 employees, prioritising technology, finance, manufacturing, and professional services. Public research must respect source terms; LinkedIn, Facebook, and Instagram are excluded. Stage 4's local-only Ollama client passed offline tests and a live chat test with Ollama 0.40.18 and `qwen3:0.6b`. Stage 11 migration was applied only to `wellspring_gtm`. The current business source is `business/WELLSPRING_HEALTH_WELLNESS_GTM_PLAN.txt`; the earlier business logic draft is superseded where inconsistent. See `docs/monitoring_and_approvals.md`, `docs/n8n_workflows.md`, and `docs/user_guide.md`.
## Project context

The WellSpring GTM system supports the company's own customer acquisition for B2B workplace wellness services. The current initial ICP and target industries are in the owner-provided business plan. Do not invent service details, qualification scores, or unsupported health outcomes.

## Run the foundation (Stage 2)

From this folder, run `python -m app.main`. It validates basic environment settings and logs startup; the Stage 2 entry point does not itself connect to a database or external service. Stage 3 database connection support has been verified separately.

## Open the command centre (Stage 14)

Install project dependencies with `python -m pip install -r requirements.txt`, then run `python -m streamlit run app/dashboard.py`. The local development dashboard binds to `127.0.0.1` and reads only the dedicated `wellspring_gtm` database. The hosted dashboard is the deployed Streamlit Community Cloud app linked above and uses the configured TiDB Cloud database. It shows persisted workflow, company, research, qualification, draft, and approval data. Approval decisions are recorded in the database but do not execute CRM or outreach actions. External integrations are not called just by opening the page.

On Windows, `.\run_dashboard.ps1` is a shortcut for starting the local dashboard. The hosted deployment is live; see [deployment and access](docs/deployment_and_access.md) for current access boundaries.

## Project map

- `AGENTS.md` — project rules and stage workflow.
- `PROJECT_PLAN.md` — business context, constraints, and roadmap.
- `business/` — owner source document and topic-based business context.
- `docs/` — technical and user guidance.
- `docs/free_research_workflow.md` — no-paid-API public research sources, quality notes, and workflow.
- `docs/launch_readiness.md` and `docs/video_demo_script.md` — launch dependencies and the later live walkthrough plan.
- `docs/deployment_and_access.md` — local launch and remote access boundaries.
- `app/` — Python application foundation.
- `app/prospecting/` — sourced candidate models, CSV intake, and a pluggable prospecting engine.
- `app/qualification/` — cited evidence assessments and human-selected ICP outcomes; no scoring rules are active.
- `app/outreach/` — channel-neutral, unsent outreach draft generation.
- `app/integrations/google_sheets.py` — Google Sheets read/import and explicitly approved export adapter.
- `app/integrations/hubspot.py` — domain-based duplicate check and explicitly approved, audit-logged company create adapter.
- `tests/` — focused tests for implemented foundation behavior.

Ollama configuration uses `OLLAMA_BASE_URL` (local address only), `OLLAMA_MODEL` (a model installed by the owner), and `OLLAMA_TIMEOUT_SECONDS`. The connector does not download models or send data to external services.
# Monitoring and approvals

The Streamlit command centre is the hosted monitoring and approval interface, with local execution available for development. The Stage 11 approval queue and decision trail are implemented. Optional SMTP notices are disabled by default and are not automatically triggered. See [the monitoring and approvals guide](docs/monitoring_and_approvals.md).
