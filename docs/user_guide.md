# User Guide

**Status:** The Stage 14 Streamlit command centre is implemented. It reads persisted company, research, qualification, draft, execution, and approval data, and provides an audited approval/rejection form. It does not execute external actions or call external integrations when opened.

The eventual guide will explain how to import/review records, inspect evidence, understand qualification and uncertainty, create outreach drafts, approve or reject actions, inspect execution history, and respond to integration failures. No user-facing application exists yet.

## Monitoring and approvals

Run `python -m streamlit run app/dashboard.py` from the project directory to open the dashboard at `http://127.0.0.1:8501`. It only binds to the local laptop. The page shows database content after connecting to `wellspring_gtm`; it does not call Google, HubSpot, n8n, Ollama, or SMTP during page load. Its Connections tab describes local configuration and does not claim unverified integrations are connected. The dashboard refresh button reloads current database values; there is no background refresh or always-on service.

The approval queue is implemented in Stage 11. Decisions are recorded in `wellspring_gtm`; they do not themselves run outreach or modify HubSpot. Manual and scheduled, read-only n8n workflow exports for viewing pending requests are available in `exports/n8n/`; see [n8n workflow setup](n8n_workflows.md). They have not been imported or run in n8n. The Approvals tab lets a named reviewer approve or reject a request and requires a reason. An optional SMTP notifier can send informational pending-review notices when explicitly configured and enabled. It is disabled by default, and no email has been sent. Email cannot approve an action. See [Monitoring and approvals](monitoring_and_approvals.md).

## Prospect candidate CSV format

The Stage 6 importer accepts these column names:

- Required: `company_name`, `source_url`.
- Optional: `domain`, `website_url`, `industry`, `country_code`.

Every row needs a link showing where the candidate came from. The importer does not verify the source, qualify the company, or enrich missing fields. The prospecting engine stores new candidates in the dedicated project schema and skips an existing company when its domain matches. These interfaces are not yet connected to actions in the dashboard.

## Qualification review

The Stage 7 model records a human's assessment of geography, industry, company size, workforce/organisational fit, wellness relevance, buying signal, stakeholder access, and timing. Each `fit`, `not_fit`, or `conflicting` assessment needs cited evidence. An `unknown` assessment requires a note explaining what is missing. The reviewer selects one of the documented outcomes and writes a rationale. The code does not compute numeric scores or decide the outcome automatically. Migration `app/database/migrations/002_qualification_reviews.sql` has been applied to the dedicated `wellspring_gtm` schema. The dashboard shows recorded reviews but does not yet provide a qualification review entry form.

## Outreach drafts

Stage 8 generates a channel-neutral draft from confirmed WellSpring description and an optional human-verified fact with its source URL. The channel remains unset, and the database permits only `draft` status. Nothing is sent or approved by this module. Migration `app/database/migrations/003_outreach_drafts.sql` has been applied to `wellspring_gtm`.

## Google Sheets

Stage 9 can read a selected Google Sheets A1 range as sourced prospect candidates and can append caller-selected rows only when the caller confirms human approval. Import rows need `company_name` and `source_url` headers; `domain`, `website_url`, `industry`, and `country_code` are optional. See [Google Sheets setup](integrations.md#google-sheets-setup). No Google account is connected until local OAuth setup is completed and `python -m app.integrations.google_sheets_status` succeeds.

## Core operating principles

- Review the business documents as the source of truth.
- Treat AI-generated text as a draft requiring human review.
- Verify source-backed details before using them externally.
- Do not send outreach or synchronize CRM changes without required approval.
- Escalate unknown or conflicting information instead of guessing.

## HubSpot

Stage 10 can check the HubSpot Companies API, search by domain, and create one company after human approval. It sends only the company's name, domain, and optional website. Existing matches are not modified. See [HubSpot company sync](integrations.md#hubspot-company-sync). The project API key is not configured, and the connected portal has not completed onboarding.
