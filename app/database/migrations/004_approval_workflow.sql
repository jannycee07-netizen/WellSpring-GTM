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
    CONSTRAINT fk_approval_request_execution FOREIGN KEY (workflow_execution_id)
        REFERENCES wellspring_gtm.workflow_executions (execution_id) ON DELETE RESTRICT,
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
    CONSTRAINT fk_approval_event_request FOREIGN KEY (approval_request_id)
        REFERENCES wellspring_gtm.approval_requests (id) ON DELETE RESTRICT,
    KEY idx_approval_events_request_time (approval_request_id, occurred_at)
) ENGINE=InnoDB;
