-- StreetLens Flyway V1: PostGIS extension and Identity / Security tables
-- Authoritative source: docs/architecture/database-schema-reference.yaml (v2.2.0)
-- Note: user_profiles.preferred_area_id FK -> pilot_areas.id is added in V2 once pilot_areas exists.

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE user_profiles (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    firebase_uid varchar(128) UNIQUE,
    email varchar(255) NOT NULL UNIQUE,
    display_name varchar(80) NOT NULL,
    account_status varchar(24) NOT NULL DEFAULT 'active'
        CHECK (account_status IN ('active', 'suspended', 'deleted')),
    preferred_area_id uuid,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    deleted_at timestamptz
);

CREATE INDEX idx_user_profiles_status ON user_profiles (account_status);
CREATE INDEX idx_user_profiles_preferred_area ON user_profiles (preferred_area_id);

CREATE TABLE roles (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name varchar(32) NOT NULL UNIQUE
        CHECK (name IN ('user', 'moderator', 'admin'))
);

CREATE TABLE user_roles (
    user_id uuid NOT NULL REFERENCES user_profiles (id) ON DELETE CASCADE,
    role_id uuid NOT NULL REFERENCES roles (id) ON DELETE RESTRICT,
    assigned_by uuid REFERENCES user_profiles (id) ON DELETE SET NULL,
    assigned_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, role_id)
);

CREATE INDEX idx_user_roles_role_id ON user_roles (role_id);

CREATE TABLE refresh_tokens (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES user_profiles (id) ON DELETE CASCADE,
    family_id uuid NOT NULL,
    token_hash char(64) NOT NULL UNIQUE,
    expires_at timestamptz NOT NULL,
    revoked_at timestamptz,
    replaced_by_token_id uuid REFERENCES refresh_tokens (id) ON DELETE SET NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_refresh_tokens_user_family ON refresh_tokens (user_id, family_id);
CREATE INDEX idx_refresh_tokens_expires ON refresh_tokens (expires_at);

CREATE TABLE email_otp_challenges (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    email varchar(255) NOT NULL,
    otp_hash char(64) NOT NULL,
    attempts integer NOT NULL DEFAULT 0
        CHECK (attempts >= 0 AND attempts <= 5),
    expires_at timestamptz NOT NULL,
    consumed_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_email_otp_email_created ON email_otp_challenges (email, created_at);
CREATE INDEX idx_email_otp_expires ON email_otp_challenges (expires_at);
