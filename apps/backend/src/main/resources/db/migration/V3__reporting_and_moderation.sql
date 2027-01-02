-- StreetLens Flyway V3: Community Reporting & Moderation
-- Authoritative source: docs/architecture/database-schema-reference.yaml (v2.2.0)

CREATE TABLE user_reports (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid NOT NULL REFERENCES user_profiles (id) ON DELETE RESTRICT,
    pilot_area_id uuid NOT NULL REFERENCES pilot_areas (id) ON DELETE RESTRICT,
    road_segment_id uuid REFERENCES road_segments (id) ON DELETE SET NULL,
    category varchar(48) NOT NULL
        CHECK (category IN (
            'blocked_footpath',
            'damaged_footpath',
            'construction_obstruction',
            'waterlogging',
            'parked_vehicle_obstruction',
            'missing_or_damaged_crossing',
            'other_pedestrian_issue'
        )),
    description text NOT NULL CHECK (char_length(description) BETWEEN 10 AND 500),
    status varchar(24) NOT NULL DEFAULT 'draft'
        CHECK (status IN (
            'draft', 'pending', 'approved', 'rejected',
            'flagged', 'resolved', 'expired', 'withdrawn'
        )),
    location geometry(Point, 4326) NOT NULL,
    version integer NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_user_reports_user_created ON user_reports (user_id, created_at);
CREATE INDEX idx_user_reports_status_area ON user_reports (status, pilot_area_id);
CREATE INDEX idx_user_reports_location_gist ON user_reports USING gist (location);

CREATE TABLE report_media (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    report_id uuid NOT NULL REFERENCES user_reports (id) ON DELETE CASCADE,
    cloudinary_public_id varchar(255) NOT NULL UNIQUE,
    secure_url text NOT NULL,
    mime_type varchar(32) NOT NULL
        CHECK (mime_type IN ('image/jpeg', 'image/png', 'image/webp')),
    size_bytes integer NOT NULL CHECK (size_bytes > 0 AND size_bytes <= 5242880),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_report_media_report_id ON report_media (report_id);

CREATE TABLE report_status_history (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    report_id uuid NOT NULL REFERENCES user_reports (id) ON DELETE CASCADE,
    from_status varchar(24)
        CHECK (from_status IS NULL OR from_status IN (
            'draft', 'pending', 'approved', 'rejected',
            'flagged', 'resolved', 'expired', 'withdrawn'
        )),
    to_status varchar(24) NOT NULL
        CHECK (to_status IN (
            'draft', 'pending', 'approved', 'rejected',
            'flagged', 'resolved', 'expired', 'withdrawn'
        )),
    changed_by uuid REFERENCES user_profiles (id) ON DELETE SET NULL,
    reason varchar(300),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_report_status_history_report ON report_status_history (report_id, created_at);

CREATE TABLE moderation_actions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    report_id uuid NOT NULL REFERENCES user_reports (id) ON DELETE CASCADE,
    moderator_id uuid NOT NULL REFERENCES user_profiles (id) ON DELETE RESTRICT,
    action varchar(24) NOT NULL
        CHECK (action IN ('approve', 'reject', 'flag', 'resolve', 'expire')),
    reason varchar(300),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_moderation_actions_report ON moderation_actions (report_id, created_at);
CREATE INDEX idx_moderation_actions_moderator ON moderation_actions (moderator_id);
