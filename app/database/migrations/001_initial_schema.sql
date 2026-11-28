CREATE TABLE IF NOT EXISTS wellspring_gtm.schema_migrations (
    version VARCHAR(64) PRIMARY KEY,
    applied_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.companies (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    domain VARCHAR(255) NULL,
    website_url VARCHAR(2048) NULL,
    industry VARCHAR(255) NULL,
    country_code CHAR(2) NULL,
    employee_count INT UNSIGNED NULL,
    source_url VARCHAR(2048) NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    UNIQUE KEY uq_companies_domain (domain),
    KEY idx_companies_name (company_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.contacts (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    first_name VARCHAR(150) NULL,
    last_name VARCHAR(150) NULL,
    job_title VARCHAR(255) NULL,
    email VARCHAR(320) NULL,
    profile_url VARCHAR(2048) NULL,
    source_url VARCHAR(2048) NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    CONSTRAINT fk_contacts_company FOREIGN KEY (company_id)
        REFERENCES wellspring_gtm.companies (id) ON DELETE RESTRICT,
    UNIQUE KEY uq_contacts_company_email (company_id, email),
    KEY idx_contacts_name (last_name, first_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.research_records (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    subject VARCHAR(255) NOT NULL,
    finding TEXT NOT NULL,
    evidence_type VARCHAR(80) NOT NULL DEFAULT 'observed',
    source_url VARCHAR(2048) NULL,
    confidence DECIMAL(5,4) NULL,
    collected_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    last_verified_at DATETIME(6) NULL,
    CONSTRAINT fk_research_company FOREIGN KEY (company_id)
        REFERENCES wellspring_gtm.companies (id) ON DELETE RESTRICT,
    KEY idx_research_company_collected (company_id, collected_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.workflow_executions (
    execution_id CHAR(36) NOT NULL PRIMARY KEY,
    workflow_name VARCHAR(150) NOT NULL,
    agent_name VARCHAR(150) NULL,
    started_at DATETIME(6) NOT NULL,
    completed_at DATETIME(6) NULL,
    runtime_seconds DECIMAL(14,6) NULL,
    status ENUM('running', 'succeeded', 'partial', 'failed', 'cancelled') NOT NULL DEFAULT 'running',
    records_processed INT UNSIGNED NOT NULL DEFAULT 0,
    operations_succeeded INT UNSIGNED NOT NULL DEFAULT 0,
    operations_failed INT UNSIGNED NOT NULL DEFAULT 0,
    approval_status ENUM('not_required', 'pending', 'approved', 'rejected') NOT NULL DEFAULT 'not_required',
    error_details TEXT NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    KEY idx_executions_started (started_at),
    KEY idx_executions_status (status, started_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.execution_events (
    event_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    execution_id CHAR(36) NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    event_message TEXT NOT NULL,
    event_data JSON NULL,
    occurred_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    CONSTRAINT fk_events_execution FOREIGN KEY (execution_id)
        REFERENCES wellspring_gtm.workflow_executions (execution_id) ON DELETE RESTRICT,
    KEY idx_events_execution_time (execution_id, occurred_at)
) ENGINE=InnoDB;
