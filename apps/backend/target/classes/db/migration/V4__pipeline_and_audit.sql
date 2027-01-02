-- StreetLens Flyway V4: Pipeline Operations, Data Quality & Immutable Audit Trail
-- Authoritative source: docs/architecture/database-schema-reference.yaml (v2.2.0)

CREATE TABLE collection_runs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id uuid NOT NULL REFERENCES data_sources (id) ON DELETE RESTRICT,
    pilot_area_id uuid NOT NULL REFERENCES pilot_areas (id) ON DELETE RESTRICT,
    status varchar(24) NOT NULL
        CHECK (status IN ('running', 'success', 'partial', 'failed')),
    records_processed integer NOT NULL DEFAULT 0 CHECK (records_processed >= 0),
    started_at timestamptz NOT NULL DEFAULT now(),
    finished_at timestamptz,
    error_summary text
);

CREATE INDEX idx_collection_runs_area_started ON collection_runs (pilot_area_id, started_at);
CREATE INDEX idx_collection_runs_source ON collection_runs (source_id);

CREATE TABLE data_quality_metrics (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    pilot_area_id uuid NOT NULL REFERENCES pilot_areas (id) ON DELETE RESTRICT,
    collection_run_id uuid NOT NULL REFERENCES collection_runs (id) ON DELETE CASCADE,
    total_segments integer NOT NULL CHECK (total_segments >= 0),
    mapped_footpath_pct numeric(5, 2) NOT NULL
        CHECK (mapped_footpath_pct >= 0 AND mapped_footpath_pct <= 100),
    mapped_crossing_count integer NOT NULL DEFAULT 0
        CHECK (mapped_crossing_count >= 0),
    computed_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_dq_metrics_area_computed ON data_quality_metrics (pilot_area_id, computed_at);
CREATE INDEX idx_dq_metrics_run_id ON data_quality_metrics (collection_run_id);

CREATE TABLE audit_logs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_id uuid REFERENCES user_profiles (id) ON DELETE SET NULL,
    action varchar(64) NOT NULL,
    target_type varchar(64) NOT NULL,
    target_id uuid,
    metadata jsonb,
    ip_address varchar(64),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_audit_logs_actor_created ON audit_logs (actor_id, created_at);
CREATE INDEX idx_audit_logs_target ON audit_logs (target_type, target_id);
