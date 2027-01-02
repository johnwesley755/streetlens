-- StreetLens Flyway V6: Persistent Notifications, Device Registrations, Outboxes & Brevo Quota Ledger
-- Authoritative source: docs/architecture/database-schema-reference.yaml (v2.2.0)

CREATE TABLE device_registrations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES user_profiles (id) ON DELETE CASCADE,
    fcm_token_hash char(64),
    hmac_key_version smallint NOT NULL DEFAULT 1 CHECK (hmac_key_version >= 1),
    fcm_token_encrypted text,
    encryption_key_version smallint NOT NULL DEFAULT 1 CHECK (encryption_key_version >= 1),
    platform varchar(16) NOT NULL CHECK (platform IN ('android', 'ios')),
    app_version varchar(32),
    permission_status varchar(16) NOT NULL DEFAULT 'unknown'
        CHECK (permission_status IN ('granted', 'denied', 'unknown')),
    is_active boolean NOT NULL DEFAULT true,
    last_seen_at timestamptz NOT NULL DEFAULT now(),
    revoked_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

-- Uniqueness applies strictly to ACTIVE registrations; revoked rows clear fcm_token_hash to NULL
CREATE UNIQUE INDEX uq_device_reg_active_token_hash
    ON device_registrations (fcm_token_hash)
    WHERE is_active = true AND fcm_token_hash IS NOT NULL;

CREATE INDEX idx_device_reg_user_active ON device_registrations (user_id, is_active);
CREATE INDEX idx_device_reg_hmac_key_version ON device_registrations (hmac_key_version, is_active);

CREATE TABLE notification_preferences (
    user_id uuid PRIMARY KEY REFERENCES user_profiles (id) ON DELETE CASCADE,
    push_enabled boolean NOT NULL DEFAULT false,
    email_reports_enabled boolean NOT NULL DEFAULT false,
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE notifications (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES user_profiles (id) ON DELETE CASCADE,
    report_id uuid REFERENCES user_reports (id) ON DELETE SET NULL,
    status_history_id uuid REFERENCES report_status_history (id) ON DELETE SET NULL,
    event_type varchar(48) NOT NULL
        CHECK (event_type IN (
            'report_submitted',
            'report_approved',
            'report_rejected',
            'report_flagged',
            'report_resolved',
            'report_expired'
        )),
    title varchar(120) NOT NULL,
    body varchar(500) NOT NULL,
    dedup_key varchar(160) NOT NULL UNIQUE,
    read_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_notifications_user_created ON notifications (user_id, created_at);
CREATE INDEX idx_notifications_user_read_at ON notifications (user_id, read_at);
CREATE INDEX idx_notifications_report_id ON notifications (report_id);

-- Pure DB expansion stage (FOR UPDATE SKIP LOCKED); no lease columns needed
CREATE TABLE notification_outbox (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    notification_id uuid NOT NULL REFERENCES notifications (id) ON DELETE CASCADE,
    user_id uuid NOT NULL REFERENCES user_profiles (id) ON DELETE CASCADE,
    dedup_key varchar(160) NOT NULL UNIQUE,
    status varchar(24) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'expanded', 'skipped')),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_notification_outbox_status_created ON notification_outbox (status, created_at);
CREATE INDEX idx_notification_outbox_user ON notification_outbox (user_id);

-- Per-device FCM delivery tracker with lease + fencing claim_token
CREATE TABLE notification_deliveries (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    outbox_id uuid NOT NULL REFERENCES notification_outbox (id) ON DELETE CASCADE,
    device_id uuid NOT NULL REFERENCES device_registrations (id) ON DELETE CASCADE,
    dedup_key varchar(160) NOT NULL UNIQUE,
    status varchar(24) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'processing', 'sent', 'dead_letter', 'skipped')),
    attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0 AND attempts <= 5),
    next_attempt_at timestamptz NOT NULL DEFAULT now(),
    lease_expires_at timestamptz,
    claim_token uuid,
    fcm_message_id varchar(255),
    last_error_code varchar(64),
    sent_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_notif_deliveries_status_next ON notification_deliveries (status, next_attempt_at);
CREATE INDEX idx_notif_deliveries_outbox_id ON notification_deliveries (outbox_id);
CREATE INDEX idx_notif_deliveries_device_id ON notification_deliveries (device_id);

-- Non-OTP report lifecycle emails only (never stores OTP material)
CREATE TABLE email_outbox (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    notification_id uuid REFERENCES notifications (id) ON DELETE SET NULL,
    user_id uuid NOT NULL REFERENCES user_profiles (id) ON DELETE CASCADE,
    template_key varchar(48) NOT NULL,
    idempotency_key uuid NOT NULL UNIQUE,
    dedup_key varchar(160) NOT NULL UNIQUE,
    payload_json jsonb,
    status varchar(24) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'processing', 'sent', 'dead_letter', 'skipped')),
    attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0 AND attempts <= 5),
    next_attempt_at timestamptz NOT NULL DEFAULT now(),
    lease_expires_at timestamptz,
    claim_token uuid,
    provider_message_id varchar(128),
    quota_reserved_date date,
    last_error_code varchar(64),
    sent_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_email_outbox_status_next ON email_outbox (status, next_attempt_at);
CREATE INDEX idx_email_outbox_user_id ON email_outbox (user_id);

-- Pessimistic daily quota ledger aligned to explicitly configured BREVO_QUOTA_TIMEZONE
CREATE TABLE email_daily_usage (
    usage_date date PRIMARY KEY,
    otp_count integer NOT NULL DEFAULT 0 CHECK (otp_count >= 0),
    lifecycle_count integer NOT NULL DEFAULT 0 CHECK (lifecycle_count >= 0),
    updated_at timestamptz NOT NULL DEFAULT now()
);
