CREATE TABLE IF NOT EXISTS wellspring_gtm.qualification_reviews (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    company_id BIGINT UNSIGNED NOT NULL,
    outcome ENUM('qualified', 'needs_review', 'insufficient_information', 'disqualified') NOT NULL,
    reviewer VARCHAR(255) NOT NULL,
    rationale TEXT NOT NULL,
    reviewed_at DATETIME(6) NOT NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    CONSTRAINT fk_qualification_reviews_company FOREIGN KEY (company_id)
        REFERENCES wellspring_gtm.companies (id) ON DELETE RESTRICT,
    KEY idx_qualification_reviews_company (company_id, reviewed_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS wellspring_gtm.qualification_assessments (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    review_id BIGINT UNSIGNED NOT NULL,
    dimension ENUM(
        'geographic_fit', 'industry_fit', 'company_size', 'workforce_organisational_fit',
        'wellness_relevance', 'buying_signal', 'stakeholder_access', 'timing'
    ) NOT NULL,
    assessment ENUM('fit', 'not_fit', 'unknown', 'conflicting') NOT NULL,
    reviewer_notes TEXT NOT NULL,
    CONSTRAINT fk_qualification_assessments_review FOREIGN KEY (review_id)
        REFERENCES wellspring_gtm.qualification_reviews (id) ON DELETE RESTRICT,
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
    CONSTRAINT fk_qualification_evidence_assessment FOREIGN KEY (assessment_id)
        REFERENCES wellspring_gtm.qualification_assessments (id) ON DELETE RESTRICT,
    KEY idx_qualification_evidence_assessment (assessment_id, observed_at)
) ENGINE=InnoDB;
