-- WellSpring GTM: TiDB Cloud setup for the remaining dashboard tables.
-- Safe to run more than once. Existing tables and data are not deleted.
-- Foreign-key constraints are intentionally omitted here to avoid the
-- reference-table failure encountered in the TiDB SQL Editor. The application
-- repositories continue to write related IDs; this script preserves the
-- columns, enums, primary keys, unique constraints, and lookup indexes.

CREATE TABLE IF NOT EXISTS wellspring_gtm.qualification_reviews (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    outcome ENUM('qualified', 'needs_review', 'insufficient_information', 'disqualified') NOT NULL,
    reviewer VARCHAR(255) NOT NULL,
    rationale TEXT NOT NULL,
    reviewed_at DATETIME(6) NOT NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    KEY idx_qualification_reviews_company (company_id, reviewed_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.qualification_assessments (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    review_id BIGINT UNSIGNED NOT NULL,
    dimension ENUM(
        'geographic_fit', 'industry_fit', 'company_size',
        'workforce_organisational_fit', 'wellness_relevance',
        'buying_signal', 'stakeholder_access', 'timing'
    ) NOT NULL,
    assessment ENUM('fit', 'not_fit', 'unknown', 'conflicting') NOT NULL,
    reviewer_notes TEXT NOT NULL,
    UNIQUE KEY uq_qualification_assessment_dimension (review_id, dimension)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.qualification_evidence (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    assessment_id BIGINT UNSIGNED NOT NULL,
    finding TEXT NOT NULL,
    source_url VARCHAR(2048) NOT NULL,
    observed_at DATETIME(6) NOT NULL,
    confidence DECIMAL(5,4) NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    KEY idx_qualification_evidence_assessment (assessment_id, observed_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.outreach_drafts (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    channel VARCHAR(80) NULL,
    subject VARCHAR(500) NOT NULL,
    body TEXT NOT NULL,
    context_sources JSON NOT NULL,
    status ENUM('draft') NOT NULL DEFAULT 'draft',
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    KEY idx_outreach_drafts_company_created (company_id, created_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.approval_requests (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    workflow_execution_id CHAR(36) NULL,
    action_type ENUM(
        'outreach_send', 'hubspot_company_create', 'google_sheets_export', 'other'
    ) NOT NULL,
    target_type VARCHAR(80) NOT NULL,
    target_id VARCHAR(255) NOT NULL,
    summary VARCHAR(1000) NOT NULL,
    status ENUM('pending', 'approved', 'rejected', 'cancelled', 'expired')
        NOT NULL DEFAULT 'pending',
    requested_by VARCHAR(255) NOT NULL,
    requested_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    expires_at DATETIME(6) NULL,
    decided_by VARCHAR(255) NULL,
    decided_at DATETIME(6) NULL,
    decision_reason TEXT NULL,
    KEY idx_approval_requests_status_time (status, requested_at),
    KEY idx_approval_requests_target (target_type, target_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.approval_events (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    approval_request_id BIGINT UNSIGNED NOT NULL,
    event_type ENUM(
        'requested', 'approved', 'rejected', 'cancelled', 'expired',
        'notification_sent', 'notification_failed'
    ) NOT NULL,
    actor VARCHAR(255) NOT NULL,
    event_message VARCHAR(1000) NOT NULL,
    event_data JSON NULL,
    occurred_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    KEY idx_approval_events_request_time (approval_request_id, occurred_at)
) ENGINE=InnoDB;

INSERT IGNORE INTO wellspring_gtm.schema_migrations (version)
VALUES
    ('002_qualification_reviews'),
    ('003_outreach_drafts'),
    ('004_approval_workflow');
