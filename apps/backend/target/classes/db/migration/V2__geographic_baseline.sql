-- StreetLens Flyway V2: Geographic Baseline & Immutable Provenance (EPSG:4326)
-- Authoritative source: docs/architecture/database-schema-reference.yaml (v2.2.0)

CREATE TABLE pilot_areas (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    slug varchar(64) NOT NULL UNIQUE,
    name varchar(120) NOT NULL,
    city varchar(80) NOT NULL DEFAULT 'Chennai',
    boundary geometry(MultiPolygon, 4326) NOT NULL,
    is_active boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_pilot_areas_boundary_gist ON pilot_areas USING gist (boundary);

-- Resolve V1 -> V2 foreign key once pilot_areas exists
ALTER TABLE user_profiles
    ADD CONSTRAINT fk_user_profiles_preferred_area
    FOREIGN KEY (preferred_area_id) REFERENCES pilot_areas (id) ON DELETE SET NULL;

CREATE TABLE roads (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    pilot_area_id uuid NOT NULL REFERENCES pilot_areas (id) ON DELETE RESTRICT,
    osm_way_id bigint NOT NULL,
    name varchar(255),
    highway_type varchar(64) NOT NULL,
    geometry geometry(MultiLineString, 4326) NOT NULL,
    is_active boolean NOT NULL DEFAULT true,
    last_synced_at timestamptz NOT NULL,
    CONSTRAINT uq_roads_pilot_area_osm_way UNIQUE (pilot_area_id, osm_way_id)
);

CREATE INDEX idx_roads_pilot_area_name ON roads (pilot_area_id, name);
CREATE INDEX idx_roads_geometry_gist ON roads USING gist (geometry);

CREATE TABLE road_segments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    road_id uuid NOT NULL REFERENCES roads (id) ON DELETE CASCADE,
    source_segment_key varchar(128) NOT NULL UNIQUE,
    geometry geometry(LineString, 4326) NOT NULL,
    length_meters numeric(10, 2) NOT NULL CHECK (length_meters >= 0),
    footpath_status varchar(32) NOT NULL DEFAULT 'unknown'
        CHECK (footpath_status IN ('present', 'absent', 'unknown', 'not_mapped', 'conflicting')),
    accessibility_status varchar(32) NOT NULL DEFAULT 'unknown'
        CHECK (accessibility_status IN ('present', 'absent', 'unknown', 'not_mapped', 'conflicting')),
    wheelchair_access varchar(24) NOT NULL DEFAULT 'not_mapped'
        CHECK (wheelchair_access IN ('yes', 'limited', 'no', 'unknown', 'not_mapped')),
    is_active boolean NOT NULL DEFAULT true,
    last_updated_at timestamptz NOT NULL
);

CREATE INDEX idx_road_segments_road_id ON road_segments (road_id);
CREATE INDEX idx_road_segments_geometry_gist ON road_segments USING gist (geometry);

CREATE TABLE pedestrian_segments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    road_segment_id uuid NOT NULL REFERENCES road_segments (id) ON DELETE CASCADE,
    source_ped_key varchar(128) NOT NULL UNIQUE,
    side varchar(16) NOT NULL DEFAULT 'unknown'
        CHECK (side IN ('left', 'right', 'both', 'unknown')),
    surface varchar(64),
    width_meters numeric(5, 2) CHECK (width_meters IS NULL OR width_meters > 0),
    kerb_type varchar(32),
    tactile_paving varchar(24) NOT NULL DEFAULT 'unknown'
        CHECK (tactile_paving IN ('present', 'absent', 'unknown', 'not_mapped', 'conflicting')),
    lit varchar(24) NOT NULL DEFAULT 'unknown'
        CHECK (lit IN ('present', 'absent', 'unknown', 'not_mapped', 'conflicting')),
    geometry geometry(LineString, 4326) NOT NULL,
    is_active boolean NOT NULL DEFAULT true
);

CREATE INDEX idx_ped_segments_road_segment ON pedestrian_segments (road_segment_id);
CREATE INDEX idx_ped_segments_geometry_gist ON pedestrian_segments USING gist (geometry);

CREATE TABLE crossings (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    pilot_area_id uuid NOT NULL REFERENCES pilot_areas (id) ON DELETE RESTRICT,
    road_segment_id uuid REFERENCES road_segments (id) ON DELETE SET NULL,
    osm_node_id bigint NOT NULL,
    crossing_type varchar(32) NOT NULL DEFAULT 'unknown',
    tactile_paving varchar(24) NOT NULL DEFAULT 'unknown'
        CHECK (tactile_paving IN ('present', 'absent', 'unknown', 'not_mapped', 'conflicting')),
    kerb varchar(32) NOT NULL DEFAULT 'unknown',
    geometry geometry(Point, 4326) NOT NULL,
    is_active boolean NOT NULL DEFAULT true,
    CONSTRAINT uq_crossings_pilot_area_osm_node UNIQUE (pilot_area_id, osm_node_id)
);

CREATE INDEX idx_crossings_pilot_area ON crossings (pilot_area_id);
CREATE INDEX idx_crossings_road_segment ON crossings (road_segment_id);
CREATE INDEX idx_crossings_geometry_gist ON crossings USING gist (geometry);

CREATE TABLE data_sources (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name varchar(120) NOT NULL UNIQUE,
    license varchar(120) NOT NULL,
    base_url text,
    is_active boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE infrastructure_observations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    road_segment_id uuid NOT NULL REFERENCES road_segments (id) ON DELETE CASCADE,
    source_id uuid NOT NULL REFERENCES data_sources (id) ON DELETE RESTRICT,
    attribute varchar(64) NOT NULL,
    value varchar(128) NOT NULL,
    raw_tags jsonb,
    source_modified_at timestamptz,
    observed_at timestamptz,
    retrieved_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_infra_obs_segment_attr ON infrastructure_observations (road_segment_id, attribute, observed_at);
CREATE INDEX idx_infra_obs_source_id ON infrastructure_observations (source_id);
