# WellSpring GTM Agent --- Business Logic & Product Requirements

**Document status:** Draft v0.1; superseded where inconsistent by `WELLSPRING_HEALTH_WELLNESS_GTM_PLAN.txt`.\
**Purpose:** Business source of truth for product decisions and
instructions to Codex.\
**Owner:** Product Owner (Jane)\
**Project folder:** `wellspring-gtm-agent`

> **Decision-status convention** - **CONFIRMED:** Explicitly agreed for
> this project. - **PROPOSED:** Recommended design that requires Product
> Owner approval. - **UNDECIDED:** Must be discussed before
> implementation.
>
> Codex must not silently turn proposed or undecided items into
> permanent requirements.

------------------------------------------------------------------------

## 1. Business Overview

**WellSpring GTM Agent** is a practical, modular GTM operations system
intended to help businesses improve customer acquisition through
structured research, prospecting, qualification, workflow automation,
CRM operations, and performance visibility.

The product is intended to combine business logic with AI agents and
conventional automation. Its purpose is not to automate for automation's
sake, but to support measurable business outcomes and reduce repetitive
manual work while preserving appropriate human oversight.

**CONFIRMED at draft v0.1 (superseded by the owner update below):**
This was framed as a portfolio project to demonstrate practical GTM
Engineering, Sales Operations, data management, agentic workflows,
integrations, and business-oriented system design.

**UNDECIDED:** Whether WellSpring will initially be packaged as a
product for a specific industry, used as a general-purpose
demonstration, or adapted to individual businesses. Do not assume a
commercial product model yet.

### Owner update — 2026-11-28

Jane clarified that the current goal is to launch WellSpring's separate
integrated GTM operating system, with portfolio inclusion only after the
product is complete. The later detailed business plan now defines the B2B
corporate wellness offer, initial Nigeria ICP, priority industries, and
permitted public-source categories. The finished system should demonstrate
connected tools, live research, and a live dashboard in a video. Use the
detailed plan as the current source of truth; remaining service details and
numerical scoring rules still need owner confirmation.

## 2. Business Problem

Businesses may struggle with inconsistent or manual GTM processes, such
as: - Defining and applying an Ideal Customer Profile (ICP). - Finding
relevant target accounts. - Researching accounts and identifying timely
buying signals. - Identifying the right contacts and stakeholders. -
Collecting, validating, and enriching prospect data. - Prioritising
accounts and contacts based on fit and evidence. - Personalising
outreach with meaningful context. - Managing follow-ups without losing
track of conversations. - Maintaining accurate CRM records. -
Understanding which activities are contributing to qualified pipeline.

WellSpring should address these problems through a documented,
repeatable workflow. It must avoid creating more noise, low-quality
records, irrelevant outreach, or unnecessary automation.

## 3. Product Objectives

**PROPOSED objectives:** 1. Make prospecting and account research more
structured and repeatable. 2. Improve the relevance and quality of
target accounts and contacts. 3. Make qualification explainable, with
reasons and evidence. 4. Reduce repetitive work through automation where
it is appropriate. 5. Keep data organised and traceable across workflow
stages. 6. Support human review of sensitive or consequential decisions.
7. Provide visibility into workflow performance and business results. 8.
Deliver an end-to-end GTM workflow that can be tested and operated; after
completion, the owner may present it in a portfolio.

### Non-goals for the initial build

-   Sending mass unsolicited outreach without controls.
-   Claiming guaranteed leads, meetings, customers, or revenue.
-   Replacing human sales judgement or relationship-building.
-   Building every possible agent or integration at once.
-   Treating an AI-generated guess as verified fact.
-   Automatically purchasing services, launching campaigns, or making
    irreversible changes without explicit authorization.

## 4. Target Users and Stakeholders

**PROPOSED initial users:** - Founder or business owner. - GTM / Growth
professional. - Sales Development Representative (SDR) or Business
Development Representative (BDR). - Sales Operations or Revenue
Operations professional. - Sales manager who needs pipeline visibility.

**UNDECIDED:** Initial industry focus, business size, geography, and
whether the first demonstration is tailored to a single sample company.
These must be chosen before finalising the ICP and prospecting criteria.

## 5. Ideal Customer Profile (ICP) and Targeting

WellSpring should support a configurable ICP rather than hard-code one
universal ICP.

ICP dimensions may include: - Industry and sub-industry. - Geography and
market served. - Company size (employees, revenue, or another justified
measure). - Business model. - Technologies or tools used, where relevant
and lawfully available. - Operational or commercial pain points. -
Growth stage. - Trigger events and buying signals. - Exclusions and
disqualifying criteria.

**PROPOSED:** ICP criteria should be divided into: - **Must-have:**
Required to be considered a fit. - **Preferred:** Improves priority but
is not mandatory. - **Disqualifiers:** Explicitly remove an account from
consideration. - **Unknown:** Data not found; must not be treated as a
positive match.

ICP configuration must be editable and versioned. Changing the ICP
should not silently rewrite historical scoring without preserving which
criteria/version was used.

## 6. GTM Strategy and Account-Based Approach

**PROPOSED:** Use a research-led, account-based approach rather than
indiscriminate list collection.

For each target account: 1. Establish why it matches the ICP. 2.
Research relevant company information using permitted sources. 3. Look
for observable buying signals or potential need. 4. Record evidence,
source, and date where available. 5. Identify relevant stakeholders and
their roles. 6. Determine what is known, unknown, and inferred. 7.
Qualify and prioritise the account. 8. Prepare an outreach angle
grounded in verified context. 9. Queue outreach for review/approval,
according to the configured policy. 10. Track activity, replies,
outcomes, and next steps.

Buying signals are reasons to investigate---not proof that a company is
ready to buy.

Possible signals (configurable by use case): - Relevant job postings or
hiring patterns. - Funding, growth, expansion, or new-market entry. -
Product launches or major announcements. - Publicly described
operational challenges. - Relevant technology or process changes. -
Marketing campaigns or events. - Observable customer experience issues,
where evidence is reliable and context is handled carefully.

## 7. End-to-End Business Workflow

**PROPOSED baseline workflow:**

`ICP & campaign configuration → account discovery → research & signal detection → stakeholder identification → data validation/enrichment → qualification & scoring → human review → outreach preparation/approval → execution → reply handling → CRM update → reporting & optimisation`

Each stage must define: - Inputs. - Required fields. - Business rules. -
Outputs. - Failure and retry conditions. - Human-review requirements. -
Audit information.

A record must not advance merely because an agent produced text. It must
meet the stage's validation requirements.

## 8. Agent Responsibilities

Agents are modular capabilities. The final names and boundaries are
**PROPOSED** and require approval.

### 8.1 Account Discovery Agent

**Purpose:** Find potential target companies from approved sources and
configured criteria.

**Responsibilities:** - Search for candidate accounts. - Capture company
identity and relevant attributes. - Check for duplicates. - Record
source and discovery date. - Return candidates with missing-data flags.

**Must not:** Mark a company qualified based only on discovery.

### 8.2 Account Research / Buying Signal Agent

**Purpose:** Gather company context and identify relevant observable
signals.

**Responsibilities:** - Research the company using approved sources. -
Summarise relevant facts. - Identify possible pain points or triggers. -
Separate verified evidence from interpretation. - Provide source
references and dates when available.

**Must not:** Invent facts, signals, technologies, challenges, or buying
intent.

### 8.3 Contact / Stakeholder Research Agent

**Purpose:** Identify relevant professional stakeholders at target
accounts.

**Responsibilities:** - Find relevant roles and publicly available
professional information through approved sources. - Map likely
operational owner, influencer, champion, and budget approver where
evidence permits. - Record confidence and evidence. - Flag missing or
uncertain role information.

**Must not:** Assume one person owns the problem, approves the budget,
and makes the final decision.

### 8.4 Data Validation / Enrichment Capability

**Purpose:** Improve completeness and reliability of records.

**Responsibilities:** - Normalise fields. - Validate formats. - Flag
conflicting information. - Track data provenance. - Avoid overwriting
higher-confidence data with lower-confidence information.

**Must not:** Treat guessed or generated values as verified enrichment.

### 8.5 Qualification & Scoring Agent

**Purpose:** Apply approved business rules consistently and explain the
outcome.

**Responsibilities:** - Evaluate ICP fit. - Evaluate buying-signal
relevance and freshness. - Assess data completeness and confidence. -
Apply disqualifiers. - Provide score, category, and explanation.

**PROPOSED:** Use separate dimensions for fit, signal strength, data
confidence, and engagement rather than blending them into an opaque
single score.

**UNDECIDED:** Scoring formula, weights, thresholds, score bands, and
exact qualification requirements. These must be designed and approved
before implementation.

### 8.6 Outreach Preparation Agent

**Purpose:** Draft relevant outreach based on approved account and
contact evidence.

**Responsibilities:** - Use verified context. - Match message angle to
persona and signal. - Produce drafts and explain the context used. -
Respect campaign messaging, tone, channel, and contact rules. - Flag
unsupported claims and missing context.

**Must not:** Send messages automatically until sending permissions,
safeguards, and approval policy have been explicitly configured.

### 8.7 Follow-up / Conversation Support Capability

**Purpose:** Help manage replies, next steps, and follow-up tasks.

**PROPOSED:** Initially classify replies and recommend next actions;
human handles or approves consequential responses.

Reply categories may include positive interest, referral, objection,
request for information, not interested, unsubscribe/opt-out,
out-of-office, and uncertain/other. Categories must be validated and
expanded as needed.

### 8.8 CRM Operations Capability

**Purpose:** Keep CRM records and activity history consistent.

**Responsibilities:** - Create or update records only according to
approved mapping rules. - Deduplicate before creating records. - Record
source, campaign, stage, activities, and timestamps. - Respect CRM
ownership and existing data. - Log failures and conflicts for review.

### 8.9 Reporting / GTM Insights Capability

**Purpose:** Provide reliable visibility into process performance.

**Responsibilities:** - Summarise workflow volumes and conversion
between stages. - Report quality and data completeness. - Show
performance by campaign, ICP, signal, persona, source, and period where
data supports it. - Highlight bottlenecks and anomalies without
presenting correlation as causation.

## 9. Business Rules and Qualification

The following are **PROPOSED principles**; specific values remain
undecided.

1.  A target account must be evaluated against a configured ICP.
2.  Missing data is unknown---not automatically a match or mismatch.
3.  Disqualifying criteria override positive indicators.
4.  Every score must be explainable in plain language.
5.  Buying signals must include evidence and, where available, a
    timestamp.
6.  Old signals may lose relevance according to configurable freshness
    rules.
7.  Account fit and buying intent are separate concepts.
8.  Contact relevance and account fit are separate concepts.
9.  Duplicate accounts and contacts must be detected before creating new
    records.
10. Outreach drafts must be based on evidence and must not fabricate
    personalisation.
11. Opt-outs and suppression rules must be honoured.
12. Uncertain classifications should be escalated for human review.
13. A successful tool call does not automatically mean a successful
    business outcome.
14. Agents must report when sources are unavailable or evidence is
    insufficient.

**UNDECIDED:** Exact score, thresholds, freshness windows, required
evidence, disqualifiers, and review rules. Codex must not invent these.

## 10. Human Oversight and Autonomy

**PROPOSED autonomy levels:**

-   **Level 0 --- Research only:** Agents retrieve, organise, and
    summarise information.
-   **Level 1 --- Recommend:** Agents score, classify, and propose
    actions.
-   **Level 2 --- Prepare:** Agents create drafts, tasks, and proposed
    CRM changes for approval.
-   **Level 3 --- Controlled execution:** Agents execute explicitly
    authorised, reversible actions under configured safeguards.
-   **Level 4 --- High-impact actions:** Remain human-approved unless a
    specific, separately approved policy authorises otherwise.

Initial build should favour Levels 0--2. Any sending of outreach,
changes to live CRM data, bulk actions, or external commitments must
have a clearly defined approval and rollback/audit policy.

## 11. CRM and Pipeline Management

**PROPOSED:** Maintain a structured record of accounts, contacts,
research, signals, campaigns, activities, qualification, and
opportunities.

Suggested lifecycle stages (to be configured, not assumed to be
universal): - Discovered - Researching - ICP Reviewed - Qualified -
Contact Identified - Outreach Drafted - Approved / Ready - Contacted -
Engaged - Meeting / Opportunity - Disqualified - Nurture - Closed (Won /
Lost, where connected to a sales process)

Stage changes must have timestamps, reasons, and relevant activity
history. The system should not move a prospect to a stage that requires
an event (such as contacted or meeting booked) unless that event has
actually occurred and is recorded.

**UNDECIDED:** Final pipeline stages, CRM field mapping, system of
record, and whether HubSpot is the authoritative CRM for the initial
demonstration.

## 12. Data Management and Provenance

Every important data item should, where feasible, preserve: - Value. -
Source. - Source URL or reference. - Collection timestamp. - Last
verified timestamp. - Confidence or validation status. - Which
workflow/agent produced or changed it. - Human edits and history.

Data categories should be defined before collection. Collect only
information needed for the approved GTM purpose and use sources and
processing methods that comply with applicable laws, platform terms, and
privacy expectations.

**PROPOSED:** Establish retention, deletion, access, and sensitive-data
rules before connecting real prospect data.

## 13. Automation and Workflow Orchestration

n8n is a planned orchestration tool. It should coordinate defined
workflows, not become the place where undocumented business logic is
scattered.

Each workflow must document: - Trigger and schedule. - Inputs and
prerequisites. - Steps and agent/tool calls. - Validation. - Approval
gates. - Error handling and retry policy. - Duplicate prevention /
idempotency. - Logging and monitoring. - Outputs and downstream actions.

Failures must be visible. The system must not silently skip records or
repeatedly perform an action because a workflow retried.

## 14. Planned Technology Stack

**CONFIRMED as planned project tools, subject to staged
implementation:** - Python: application logic and agent/tool
orchestration. - MySQL: structured persistence. - Ollama: local model
experimentation/inference. - n8n: workflow orchestration and
integrations. - Streamlit: user interface and dashboard. - HubSpot: CRM
integration and pipeline operations. - Google Sheets: supporting data
review, reporting, and workflows.

These tools are not required to be connected in the first milestone.
Select architecture and integration order based on the approved workflow
and feasibility.

**UNDECIDED:** Architecture, specific libraries, model selection,
deployment environment, authentication, API access, and integration
sequence.

## 15. Dashboard and Performance Metrics

**PROPOSED dashboard sections:**

### Workflow health

-   Records processed.
-   Success/failure counts.
-   Pending approvals.
-   Retry/error volume.
-   Data completeness.

### Prospecting and qualification

-   Accounts discovered.
-   Accounts researched.
-   ICP-fit distribution.
-   Qualified accounts.
-   Disqualification reasons.
-   Contacts identified.
-   Research coverage and confidence.

### Outreach and engagement (only when actual activity data is available)

-   Drafts prepared and approved.
-   Messages sent.
-   Delivery and bounce data, if available.
-   Replies.
-   Positive replies.
-   Opt-outs.
-   Meetings booked and attended, if recorded.

### Pipeline and business outcomes

-   Opportunities created.
-   Pipeline value, if reliably captured.
-   Stage conversion.
-   Won/lost outcomes.
-   Results by ICP, campaign, signal, source, and persona where sample
    size and data quality are sufficient.

Metrics must have documented definitions, denominators, time windows,
and data sources. Do not fabricate or estimate business outcomes from
activity counts.

## 16. Security, Privacy, and Compliance

**PROPOSED requirements:** - Never hard-code secrets, tokens, passwords,
or API keys in source code. - Use environment variables or an approved
secret-management mechanism. - Do not expose secrets in logs,
screenshots, dashboards, or Git. - Use least-privilege access. - Protect
sensitive prospect/customer data. - Respect opt-outs, suppression lists,
and applicable communication rules. - Review data source terms and
applicable privacy/marketing laws. - Provide safe test data for
development. - Require approval for risky actions and bulk execution. -
Log actions sufficiently for audit without logging unnecessary sensitive
information.

Codex must flag security or compliance concerns and stop before
implementing a risky feature that lacks an approved policy.

## 17. Testing and Acceptance Criteria

Every feature should have: - Unit tests for business rules. -
Integration tests for connectors (using mocks or sandbox/test accounts
when possible). - Validation tests for malformed, missing, and
conflicting data. - Duplicate-handling tests. - Error, retry, and
timeout tests. - Human-approval tests where required. - A clear
acceptance checklist.

A feature is not complete merely because code was generated. It must be
run and tested, results documented, known limitations stated, and
Product Owner approval obtained.

## 18. Initial Project Milestones

**PROPOSED staged delivery:**

### Milestone 1 --- Business definition

-   Confirm project use case and sample business.
-   Define initial ICP and exclusions.
-   Define the workflow and qualification logic.
-   Approve data requirements and autonomy levels.

### Milestone 2 --- Foundation

-   Repository and folder structure.
-   Configuration and environment setup.
-   Database schema and safe test data.
-   Basic logging and tests.

### Milestone 3 --- Core workflow

-   Account discovery using an approved source or sample dataset.
-   Research and evidence capture.
-   Stakeholder identification.
-   Qualification and explainable scoring.

### Milestone 4 --- Human review interface

-   Streamlit interface to review accounts, evidence, scores, and
    recommendations.
-   Approve, reject, or edit proposed next actions.

### Milestone 5 --- CRM and workflow integration

-   Integrate approved CRM mapping and sandbox/test connection.
-   Automate selected workflow steps through n8n.
-   Add failure handling and audit trail.

### Milestone 6 --- Outreach preparation and controlled execution

-   Draft evidence-based outreach.
-   Add approval, suppression, and execution safeguards.
-   Do not enable live sending until explicitly approved.

### Milestone 7 --- Reporting and demonstration

-   Dashboard metrics.
-   End-to-end testing.
-   Document limitations and results.
-   Prepare portfolio screenshots and walkthrough.

The milestones may change after business requirements are confirmed. Do
not build all milestones at once.

## 19. Definition of Done

A milestone is complete only when: 1. Its business objective and scope
are understood. 2. Requirements and business rules are documented. 3.
Code and configuration are created for the approved scope. 4. Tests are
run and results reported. 5. Errors and limitations are documented. 6.
Security and data safeguards are checked. 7. The workflow is
demonstrated with test data. 8. The Product Owner has reviewed and
approved it.

## 20. Product Owner Decisions Required

These questions must be resolved progressively; they are not permission
for Codex to make assumptions:

1.  What business or sample company will the initial workflow serve?
2.  Which industry and ICP should be prioritised for the first use case?
3.  What exact problem and offer will the sample company be selling?
4.  Which geographies and company-size bands are in scope?
5.  Which sources are approved for company and contact discovery?
6.  What qualification rules and disqualifiers apply?
7.  What score dimensions, weights, and thresholds should be used?
8.  Which CRM is the system of record for the first demo?
9.  What outreach channels are in scope?
10. What must remain human-approved?
11. What data retention and suppression rules are required?
12. What outcomes should the dashboard measure?

------------------------------------------------------------------------

## Instructions to Codex

This document is the business source of truth for WellSpring GTM Agent.

-   Read it before designing or writing implementation code.
-   Respect the **CONFIRMED / PROPOSED / UNDECIDED** labels.
-   Do not invent missing business rules, ICP criteria, scoring
    thresholds, data sources, credentials, or success metrics.
-   If a requirement is undecided and necessary for the next stage, stop
    and ask the Product Owner concise questions.
-   Build in small, approved stages. Do not implement the entire project
    in one pass.
-   Explain technical choices in plain language and connect them to the
    business requirement.
-   Keep business logic testable and separate from UI, integrations, and
    model prompts wherever practical.
-   Use safe test data until live-data permissions and safeguards are
    approved.
-   Test each stage and report what was actually tested; never claim a
    test passed if it was not run.
-   Keep a changelog of business-rule decisions and implementation
    changes.
-   Wait for the Product Owner's approval before moving to the next
    milestone or enabling consequential actions.

**End of document.**
