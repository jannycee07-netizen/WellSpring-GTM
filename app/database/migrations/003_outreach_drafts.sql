CREATE TABLE IF NOT EXISTS wellspring_gtm.outreach_drafts (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    channel VARCHAR(80) NULL,
    subject VARCHAR(500) NOT NULL,
    body TEXT NOT NULL,
    context_sources JSON NOT NULL,
    status ENUM('draft') NOT NULL DEFAULT 'draft',
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    CONSTRAINT fk_outreach_drafts_company FOREIGN KEY (company_id)
        REFERENCES wellspring_gtm.companies (id) ON DELETE RESTRICT,
    KEY idx_outreach_drafts_company_created (company_id, created_at)
) ENGINE=InnoDB;
