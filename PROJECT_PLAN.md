# Project Plan

## Objective

Build a reliable, maintainable GTM Intelligence & Automation Agent for WellSpring. The current owner-provided business plan and ICP are `business/WELLSPRING_HEALTH_WELLNESS_GTM_PLAN.txt`. `business/WELLSPRING_BUSINESS_LOGIC.md` is an earlier draft and is superseded where inconsistent. Preserve decision labels in the current plan as its contents are organized in topic documents.

## Business source and decision labels

- **CONFIRMED** means explicitly agreed in the source document.
- **PROPOSED** means recommended and still requires owner approval.
- **UNDECIDED** means discuss before implementation; do not resolve by assumption.
- Service categories labelled proposed and owner-confirmation items are not blanket approval for all deliverables or application behavior.

## Confirmed project context

WellSpring Health & Wellness sells B2B corporate health education and workplace wellness programmes. The separate WellSpring GTM operating system is being built to launch and acquire customers for those services; it is not itself a portfolio project. The initial target is Nigerian corporate organisations of approximately 50–500 employees, prioritising technology, finance, manufacturing, and professional services. The system's research, prospecting, qualification, workflow, CRM, and reporting capabilities should share data through central MySQL and communicate across the end-to-end process. The finished system should demonstrate connected tools, live research, and a live dashboard through a video walkthrough. The owner may add it to a portfolio after completion. Service-category details, qualification weights, and actual service/delivery specifics remain subject to owner confirmation. Preserve human review for outreach and consequential actions.

The planned project tools are Python, MySQL, Ollama, n8n, Streamlit, HubSpot, and Google Sheets, subject to staged implementation. Planned tools are not proof of a live connection.

## ICP and business strategy context

Initial ICP: Nigerian corporate organisations with approximately 50–500 employees, prioritising technology, finance, manufacturing, and professional services. Qualification should consider geographic, industry, size, organisational, wellness relevance, signal, stakeholder, and timing evidence. Do not qualify accounts based only on industry, size, HR presence, events, or general announcements. Numerical weights and thresholds require owner approval. The target customers of the GTM operation are buyers of WellSpring's own workplace wellness services.

The research plan permits Google Search discovery, public company sites, directories, public announcements, and accessible public event/business information, subject to terms and access restrictions. LinkedIn, Facebook, and Instagram are excluded. Google Search is not evidence that a free/unrestricted official API exists. Jane has confirmed the project must use free alternatives and no paid APIs. Use manual search and public downloadable data, verify through official/company-owned sources, and do not scrape search results pages. See `docs/free_research_workflow.md`. Preserve source URL, dates, evidence, relevance, confidence, and next action. Scoring weights, CRM system of record, and outreach channels remain undecided.

## Stage 1 scope and status

Create the project foundation and business-document templates. Identify missing information without inventing it. Stage 1 is complete.

## Stage 2 scope and status

Establish the Python package, environment-based settings, logging, entry point, and focused tests. Stage 2 is complete.

## Mandatory 18-stage roadmap

1. Inspect the project folder; create foundation and documentation. **Complete**
2. Build Python application foundation and configuration. **Complete**
3. Implement MySQL architecture, repositories, and event tracking. **Complete; verified against the dedicated project schema**
4. Integrate and test Ollama. **Complete; offline suite and live chat test passed with the local `qwen3:0.6b` model**
5. Build company research engine. **Complete; provider-neutral orchestration, source-backed persistence, and a standard-library public-site adapter with access checks. Live external source checks remain part of end-to-end testing**
6. Build prospecting and enrichment agents. **Complete; CSV candidate source, provenance validation, duplicate checks, and run auditing. Automatic downloading of public lists is deferred; no paid or live search API is used**
7. Build ICP qualification and scoring. **Core complete; evidence matrix and human-selected review outcome are stored and audited. Numerical scoring and automated qualification thresholds remain off pending owner approval**
8. Build outreach generation. **Core complete; channel-neutral drafts use confirmed WellSpring language, optional source-backed context, and remain unsent.**
9. Integrate Google Sheets. **Local OAuth/API adapter, sourced prospect import, human-approved export guard, and audited export flow implemented. Account authorization and live connection check remain pending local OAuth setup.**
10. Integrate HubSpot CRM. **Local company-only adapter complete; portal onboarding/API key pending.**
11. Build email notifications and human approval system. **Approval queue, audit trail, expiry/cancellation, and optional disabled-by-default SMTP notices implemented; dashboard arrives in Stage 14.**
12. Integrate n8n and create workflow exports. **Read-only pending-approval workflow JSON prepared; n8n instance import and runtime check pending.**
13. Implement scheduling and unattended operation. **Disabled 15-minute, read-only n8n polling export prepared in Africa/Lagos time; runtime activation pending an n8n instance and manual configuration.**
14. Build Streamlit command centre. **Local dashboard implemented with monitoring views and audited human approval/rejection; binds only to localhost.**
15. Perform end-to-end testing. **36 offline unit tests pass; dashboard load and Stage 11 migration were checked locally. Live external integration flow is pending credentials and an n8n instance.**
16. Implement analytics, monitoring, and recovery. **Dashboard now includes execution summaries, a 14-day trend, active/failed run lists, applied migrations, and a manual recovery guide; no automatic replay.**
17. Prepare deployment and remote access. **Local Windows launcher and secure localhost runbook prepared; remote hosting/access remain unconfigured pending account, authentication, and data-location decisions.**
18. Complete launch readiness, system documentation, and live video demonstration; prepare portfolio materials after the product is complete. **Local launch-readiness assessment and video script are prepared; live demonstration and go-live remain pending connected integrations and verified workflow data.**

Work on the stages in order. Jane has explicitly asked to continue through the project today, so proceed through implementation stages without asking for approval after each one. This authorizes local project work only; external account connections, purchases, outbound messages, CRM updates, and changes outside `wellspring_gtm` still require their existing approvals and safeguards.

## Operational and security constraints

- Never commit secrets; `.env.example` contains placeholders only.
- Do not represent a configured integration as connected without a successful health check.
- Do not claim 24/7 operation for a local laptop deployment.
- No external account creation, purchases, or service connections without approval.
- Distinguish mock tests from live integration tests. Report only tests actually run.
- Prefer autonomy Levels 0–2 (research, recommendations, preparation) initially. Outreach sending, live CRM changes, bulk actions, and external commitments need an approved policy, safeguards, and audit/rollback requirements.

## Current status and next stage

Stages 1–18 have local implementations or prepared handoff materials. Stage 5 uses a standard-library public-site adapter; live source checks remain for end-to-end work. Stage 6 supports source-backed CSV prospect intake; public list downloads remain manual. Stage 7 stores a human-selected qualification outcome without automated scoring. Migration `002_qualification_reviews` is applied only to `wellspring_gtm`. Stage 8 creates channel-neutral, unsent drafts. Stage 9 supports Google Sheets OAuth/API prospect intake and human-approved, audited exports; local OAuth, spreadsheet ID, and live health check are pending. Stage 10 supports read-only HubSpot health checks, domain-based duplicate search, and a human-approved, audited single-company creation using only company name, domain, and optional website; no record was created or updated. The portal onboarding is incomplete and the project API token is not configured. Neither Stage 9 nor Stage 10 project integration has passed a live API check. Stage 11 adds a queue with requested/approved/rejected/cancelled/expired audit events; approvals record decisions only and do not execute actions. SMTP notices are optional and disabled by default; no email was sent. The Stage 11 migration was applied only to `wellspring_gtm`. Stage 12 prepares a manually triggered, read-only n8n export for pending approvals. Stage 13 prepares a separate disabled 15-minute read-only poll in `Africa/Lagos` time. Neither workflow has been imported or runtime-tested because no n8n instance is connected. They do not send notices or perform writes. A laptop-based n8n instance must be running for schedules to execute; this is not a 24/7 hosted service. Stage 14 adds the local-only Streamlit dashboard. Stage 15 passed 36 offline tests and locally loaded the dashboard; Google Sheets, HubSpot, SMTP, and n8n end-to-end checks remain unavailable until configured. Stage 16 adds read-only execution analytics and manual recovery guidance, without automatic replay. Stage 17 prepares a local Windows launcher and access/security runbook; remote hosting is not configured. Stage 18 prepares the launch-readiness assessment and video script; live launch and recording await connected accounts and verified workflow data. See `docs/monitoring_and_approvals.md`, `docs/integrations.md`, and `docs/n8n_workflows.md`. Continue through locally buildable stages on Jane's instruction, and report external account setup and owner decisions as dependencies. WellSpring is a separate operational product for launch, not a portfolio project. Its current B2B offer and Nigerian ICP are documented in `business/WELLSPRING_HEALTH_WELLNESS_GTM_PLAN.txt`; avoid LinkedIn, Facebook, and Instagram. The no-cost research workflow is in `docs/free_research_workflow.md`. Qualification weights, CRM system-of-record behavior, and outreach channels remain undecided.
