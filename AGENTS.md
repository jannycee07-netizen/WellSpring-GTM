# WellSpring GTM Agent — Project Instructions

## Purpose

Build the WellSpring GTM Intelligence & Automation Agent as a reliable business application. The project owner is a beginner; explain technical work in plain language and give one manageable action at a time.

## Authoritative business context

`business/WELLSPRING_HEALTH_WELLNESS_GTM_PLAN.txt` is the current owner-provided business plan and ICP. `business/WELLSPRING_BUSINESS_LOGIC.md` is an earlier draft; use it only where it does not conflict with the current plan. Derived files in `business/` organize the current plan by topic. Preserve confirmed, proposed, and owner-confirmation distinctions. Read relevant documents before changing business logic. Never infer WellSpring facts from Jane's other healthcare projects, public examples, or the proposed technology stack.

- Do not invent products, services, pricing, target markets, qualification criteria, or operational rules.
- Mark unanswered items as `Needs owner input`; ask Jane to clarify before implementing dependent business logic.
- Keep business-specific rules configurable where practical.
- When business documents change, identify affected application areas.

## Stage-by-stage workflow

Follow the 18 stages in `PROJECT_PLAN.md` in order. Jane has explicitly asked to continue through the project today; proceed through locally buildable implementation stages without stopping for stage-by-stage approval. At each stage, state the objective and relevant business context, explain results in beginner-friendly language, run and report only checks actually performed, and clearly identify remaining dependencies. External account connections, purchases, outbound messages, CRM updates, and changes outside `wellspring_gtm` continue to require their existing approval and safeguards.

## Technical constraints

- Use Python, MySQL, Ollama, n8n Community Edition, and Streamlit as specified in the project plan.
- Do not substitute SQLite or PostgreSQL for MySQL without Jane's approval.
- Prefer free/open-source options and explain meaningful limits; do not buy services, create accounts, or connect external services without approval.
- Keep credentials out of source control. Use environment variables and `.env.example` placeholders.
- A configured integration is not a connected integration. Report health only from a real check.
- Do not claim functionality, test results, or 24/7 availability that has not been implemented and verified.
- Public research must respect source terms and applicable constraints; preserve source URL, timestamp, and confidence, and never fabricate contact details.
- Require human approval before external outreach or CRM writes.

## Current status

Stages 1–18 have local implementations or prepared handoff materials. Stage 3 and all migrations are restricted to the dedicated `wellspring_gtm` schema. Stage 4's local-only Ollama client passed offline tests and a live chat test using Ollama 0.40.18 and `qwen3:0.6b`. Stage 5's standard-library approved-host public website adapter passed offline checks; live source testing remains for end-to-end work. Stage 6 has source-backed CSV intake; automatic public-list downloading remains deferred. Stage 7 stores human-selected qualification outcomes without scoring; migration `002_qualification_reviews` is applied in `wellspring_gtm`. Stage 8 provides channel-neutral, unsent outreach drafts. Stage 9 provides a standard-library Google Sheets adapter for prospect intake and explicitly approved export; local OAuth and a live health check remain pending. Stage 10 provides a standard-library HubSpot company adapter with domain duplicate checks and explicitly approved, audit-logged creates; onboarding is incomplete and the local project key is absent; no CRM records were written. Stage 11 provides an audited approval queue; decisions do not execute actions. The optional SMTP notifier is disabled by default and no email was sent. Stages 12–13 provide inactive n8n JSON exports to read pending approvals manually or every 15 minutes; neither has been imported or runtime-tested because no instance is connected. Stages 14–18 provide the local dashboard, 36 passing offline tests, analytics and manual recovery guidance, a localhost-only launcher, and launch/video handoff documents. Live external integrations remain unconfigured. WellSpring is a separate operational product being built for launch, not a portfolio project. Apply the current detailed business plan and preserve confirmed/proposed/owner-confirmation distinctions. Do not alter any other MySQL schema. Do not add unapproved research sources or paid data providers. Qualification weights, CRM system-of-record behavior, and outreach channels remain undecided.
