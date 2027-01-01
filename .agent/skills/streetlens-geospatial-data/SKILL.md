---
name: streetlens-geospatial-data
description: Specify and run the independent Python OSM/Overpass pipeline, normalize tags, validate Shapely EPSG:4326 geometries, and upsert into PostGIS.
---
# StreetLens Geospatial Data Collection Skill

## Activation Conditions
Load when updating data specifications or (after Phase 3 approval) implementing `data-pipeline/` collectors, normalizers, Shapely validators, or PostGIS importers.

## Purpose & Scope
Provide day-one baseline pedestrian infrastructure data for the 5 OMR pilot areas independently of user-submitted community reports.

## Responsibilities
- Overpass/OSM extraction scoped to `pilot_areas.boundary` (`EPSG:4326`).
- Normalize all 12 required OSM tags (`highway`, `footway`, `sidewalk`, `surface`, `width`, `kerb`, `tactile_paving`, `lit`, `wheelchair`, `crossing`, `smoothness`, `incline`).
- Validate geometries with Shapely, preserve raw tags in `infrastructure_observations.raw_tags`, and log `collection_runs` + `data_quality_metrics`.

## Required Files to Read
- `AGENTS.md`
- `docs/data/DATA_COLLECTION_SPECIFICATION.md`
- `docs/data/DATA_QUALITY_RULES.md`
- `docs/data/DATA_SOURCE_REGISTER.md`
- `docs/architecture/database-schema-reference.yaml`

## Technology & Architecture Rules
- Python 3.11+ with `osmnx`, `geopandas`, `shapely`, `httpx`, `pandas`, `psycopg`.
- Independent from Spring Boot API and Flutter mobile app.
- Evidence status (`present`, `absent`, `unknown`, `not_mapped`, `conflicting`) is strictly separate from freshness (`current` <= 90d, `aging` 91–180d, `stale` > 180d, `unknown`).

## Workflow
1. Load DB column `pilot_areas.boundary` (full 2D `MultiPolygon`) as `pilot_area_polygon` — **never** call Shapely `.boundary` perimeter when clipping.
2. Query Overpass sequentially (`way["highway"]`, `way["sidewalk"]`, `way["sidewalk:left"]`, `way["sidewalk:right"]`, `node["highway"="crossing"]`) with explicit `User-Agent`, >= 2s pause, and exponential backoff (`2s -> 4s -> 8s -> 16s`, max 4 retries).
3. Save raw JSON artifacts locally (gitignored) and retain original tags in `infrastructure_observations` distinguishing `source_modified_at` (OSM element timestamp, NOT field inspection), `retrieved_at`, and nullable `observed_at` (actual field observation only).
4. Normalize tags honestly (`unknown`/`not_mapped` for missing tags; never `absent`). `wheelchair=yes`->`yes`/`present`, `limited`->`limited`/`unknown` (never `conflicting`), `no`->`no`/`absent`, missing->`not_mapped`/`not_mapped`.
5. Validate/repair geometries (`shapely.is_valid` / `make_valid`); skip unrepairable rows with logs.
6. Clip multi-area ways against full 2D `pilot_area_polygon` via `shapely.intersection(road_geom, pilot_area_polygon)` (never `.boundary`; `roads.geometry` = `MultiLineString`, `road_segments.geometry` = `LineString`, extract linear components from `GeometryCollection`, skip empty/0D touches; shared-boundary smallest-`slug` tie-break for both roads and crossings), assign direct `pilot_area_id` to `crossings` (even when `road_segment_id IS NULL`), build area-scoped `source_segment_key = osm:{pilot_area_slug}:{osm_way_id}:seg:{geom_hash12}` (with full-string collision check + `:c2` suffix) and `source_ped_key`.
7. Upsert per area with `NOT NULL` OSM IDs and composite `UNIQUE (pilot_area_id, osm_way_id)` / `(pilot_area_id, osm_node_id)` in one transaction; soft-deactivate vanished rows **only for that `pilot_area_id` and only after all 4 complete-snapshot gate conditions pass** (reject HTTP `200` Overpass `"remark"` errors and skip deactivation if any source geometry failed validation); record `collection_runs` (`partial` if any area fails).
8. Compute `data_quality_metrics.mapped_footpath_pct` (excluding `unknown`/`not_mapped` from numerator).

## Security & Privacy Constraints
- Load DB credentials strictly from environment variables (`sslmode=require`); use a least-privilege pipeline role.
- Never collect or store personal data from OSM contributors beyond required ODbL attribution (`"© OpenStreetMap contributors"`).

## Failure & Edge Cases
- Overpass `429`/`5xx`/timeout -> exponential backoff; do not corrupt already-committed areas.
- Conflicting source observations -> store both immutable rows and set segment status to `conflicting`.
- Missing `observed_at` -> store `NULL` and classify freshness as `unknown`.

## Testing & Validation Requirements
- Post-approval: `cd data-pipeline; pytest -v` covering tag normalization, `shapely.is_valid`, idempotency, missing tags, and partial failures.

## Completion Checklist
- [ ] All 12 OSM tags documented and normalized honestly.
- [ ] `user_reports` tables never touched by the pipeline.
- [ ] ODbL attribution preserved.
- [ ] No invented confidence scores or arbitrary weights.

## Related Skills
`streetlens-neon-postgres`, `streetlens-core`, `streetlens-testing`.

## Prohibited Actions
- Never treat missing OSM tags as `absent` or infer pedestrian crowding from vehicle traffic.
- Never describe periodic OSM imports as real-time data.
- Never create `data-pipeline/` implementation files before explicit Phase 3 approval.
