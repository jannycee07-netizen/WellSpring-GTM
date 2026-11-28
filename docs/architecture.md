# Architecture

**Status:** Dedicated Stage 3 database foundation is implemented. Stages 5–18 provide Python interfaces and local handoff materials for public website research, sourced CSV/Google Sheets prospect intake, human-reviewed qualification, unsent outreach drafts, approved HubSpot company sync, an approval queue, prepared n8n workflow exports, a local Streamlit command centre, operational analytics, and launch documentation. Google OAuth, the project HubSpot service key, and an n8n instance are not connected; remote hosting is not configured.
## Intended component responsibilities

- Python owns business logic, agents, validation, and service interfaces.
- MySQL stores persistent companies, prospects, contacts, research, enrichment, qualification, segments, outreach drafts, approvals, executions, events, and analytics data.
- Ollama provides local AI assistance for research interpretation, classification, and draft generation.
- n8n Community Edition orchestrates scheduled and triggered workflows. Stages 12–13 include inactive manual and scheduled exports that read pending approvals only; the n8n instance is not connected yet.
- Streamlit presents the command centre and reads actual persisted state; its approval form records human decisions but does not run external actions.
- Google Sheets supports approved import/export. HubSpot receives only approved CRM synchronization.

The exact interfaces, data model, and deployment shape remain subject to business discovery and their approved implementation stages. This document does not assert any service is installed or connected.

The Stage 3 local setup is restricted to a dedicated `wellspring_gtm` schema. The bootstrap process checks that this schema does not already exist before creating it, creates a generated local MySQL account with privileges scoped to `wellspring_gtm.*`, and does not save the administrator password. It refuses to overwrite an existing project `.env` file. Migrations use fully qualified table names and never drop objects.

## Data and control principles

- Preserve source URLs, timestamps, and confidence for researched/enriched fields.
- Distinguish observed facts from AI suggestions and uncertain data.
- Require human approval before outbound communication or CRM writes.
- Record important workflow executions and errors persistently in MySQL.
- Show integration health only after actual checks.
- Keep secrets in environment-based configuration, never source control.

## Decisions still needed

- Confirm business context and user roles.
- Confirm data retention/access requirements.
- Confirm approved research sources and operating markets.
- Confirm local versus remote operation needs before deployment design is finalized.
