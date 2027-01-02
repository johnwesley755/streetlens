-- StreetLens Flyway V5: Seed RBAC roles, OpenStreetMap source, and 5 OMR pilot areas
-- WARNING: Pilot-area polygons below are coarse, non-overlapping rectangular placeholders
-- around each OMR locality for local development/testing ONLY.
-- Replace with verified authoritative administrative/ward polygons before production OSM ingestion.

INSERT INTO roles (name) VALUES
    ('user'),
    ('moderator'),
    ('admin')
ON CONFLICT (name) DO NOTHING;

INSERT INTO data_sources (name, license, base_url, is_active) VALUES
    ('OpenStreetMap', 'ODbL 1.0', 'https://www.openstreetmap.org', true)
ON CONFLICT (name) DO NOTHING;

INSERT INTO pilot_areas (slug, name, city, boundary, is_active) VALUES
    (
        'perungudi',
        'Perungudi',
        'Chennai',
        ST_Multi(ST_GeomFromText('POLYGON((80.2300 12.9560, 80.2580 12.9560, 80.2580 12.9760, 80.2300 12.9760, 80.2300 12.9560))', 4326)),
        true
    ),
    (
        'kandhanchavadi',
        'Kandhanchavadi',
        'Chennai',
        ST_Multi(ST_GeomFromText('POLYGON((80.2300 12.9760, 80.2580 12.9760, 80.2580 12.9900, 80.2300 12.9900, 80.2300 12.9760))', 4326)),
        true
    ),
    (
        'thoraipakkam',
        'Thoraipakkam',
        'Chennai',
        ST_Multi(ST_GeomFromText('POLYGON((80.2220 12.9300, 80.2500 12.9300, 80.2500 12.9560, 80.2220 12.9560, 80.2220 12.9300))', 4326)),
        true
    ),
    (
        'sholinganallur',
        'Sholinganallur',
        'Chennai',
        ST_Multi(ST_GeomFromText('POLYGON((80.2150 12.8900, 80.2450 12.8900, 80.2450 12.9180, 80.2150 12.9180, 80.2150 12.8900))', 4326)),
        true
    ),
    (
        'navalur',
        'Navalur',
        'Chennai',
        ST_Multi(ST_GeomFromText('POLYGON((80.2150 12.8350, 80.2450 12.8350, 80.2450 12.8600, 80.2150 12.8600, 80.2150 12.8350))', 4326)),
        true
    )
ON CONFLICT (slug) DO NOTHING;
