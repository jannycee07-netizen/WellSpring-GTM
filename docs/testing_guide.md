# Testing Guide

**Status:** 36 offline unit tests pass, including new Stage 11/14 guard checks for decision-only approvals, disabled-by-default email, and SELECT-only dashboard queries. The dashboard loaded from the local `wellspring_gtm` schema. The Stage 11 migration is applied there. Live end-to-end execution through Sheets, HubSpot, SMTP, or n8n remains pending integration setup; no external side effects were attempted.

## Reporting rules

- Report a check as passed only if it was actually run and passed.
- Clearly label simulated/mock checks versus live integration checks.
- Never claim a live service is healthy based only on configuration.

## Planned coverage

Database connectivity/operations, application startup, Ollama, permitted research, prospect discovery, enrichment, business-approved qualification and segmentation, outreach drafting, approval handling, Sheets, HubSpot, email, n8n, Streamlit, analytics, error handling, and duplicate prevention.

The eventual end-to-end demonstration should trace sample business data through research, discovery, enrichment, qualification, segmentation, draft, human approval, CRM synchronization, analytics, and execution history. Live integrations must be distinguished from simulated components. Current checks did not insert sample business rows or modify CRM/email/n8n state.

## Run current offline tests

From the project folder, run `python -m unittest discover -s tests`. The Ollama unit tests mock the API; the separate authorized live chat check used `qwen3:0.6b`. The Stage 3 live check verified MySQL within the dedicated project schema.
