---
name: streetlens-neon-postgres
description: Design and manage Neon PostgreSQL + PostGIS (EPSG:4326), Flyway migrations, Spring Data JPA mappings, and spatial queries.
---
# StreetLens Neon PostgreSQL & PostGIS Skill

## Activation Conditions
Load when modifying database specifications, writing (post-approval) Flyway migrations, JPA entities, spatial queries, or Neon connection configuration.

## Purpose & Scope
Maintain the canonical 26-table relational + PostGIS schema with strict integrity, spatial performance, clear separation between OSM baseline data and user reports, and PostgreSQL-backed notification/outbox tables.

## Responsibilities
- Keep `docs/architecture/database-schema-reference.yaml` and `docs/architecture/DATABASE_DESIGN.md` strictly synchronized.
- Use `EPSG:4326` geometry types with `GIST` indexes and `::geography` casts for meter-based distance queries.
- Enforce `CHECK` constraints matching OpenAPI enums (including all 8 `user_reports` states and 5 evidence states).

## Required Files to Read
- `AGENTS.md`
- `docs/architecture/database-schema-reference.yaml`
- `docs/architecture/DATABASE_DESIGN.md`
- `docs/data/DATA_QUALITY_RULES.md`

## Technology & Architecture Rules
- Neon PostgreSQL + PostGIS (`sslmode=require`); **PostGIS extension availability & tier limits remain `NEEDS VERIFICATION`**.
- Flyway is the sole schema source of truth (`spring.jpa.hibernate.ddl-auto=validate`).
- All timestamps use UTC `timestamptz`; all primary keys use `uuid` (except composite PK on `user_roles`).
- `infrastructure_observations` is immutable/append-only; `user_reports` is isolated from OSM pipeline imports.

## Workflow
1. Verify table/column/FK changes in `database-schema-reference.yaml` first.
2. Mirror exact changes in `DATABASE_DESIGN.md` and Mermaid ER diagram.
3. Follow proposed Flyway order (`V1__enable_postgis_and_identity.sql` .. `V6__notifications_and_devices.sql`) once Phase 3 is approved.
4. Keep notification tables (`device_registrations`, `notification_preferences`, `notifications`, `notification_outbox`, `notification_deliveries`, `email_outbox`, `email_daily_usage`) aligned with nullable `fcm_token_hash` + partial unique index (`WHERE is_active = true AND fcm_token_hash IS NOT NULL`), independent `hmac_key_version` & `encryption_key_version`, pure-DB `notification_outbox` expansion (`FOR UPDATE SKIP LOCKED`, no lease columns), leased/fenced `notification_deliveries` & `email_outbox` (`claim_token`, `quota_reserved_date`), pessimistic `email_daily_usage` aligned to `BREVO_QUOTA_TIMEZONE`, and explicit soft-delete/logout cleanup clearing both `fcm_token_hash` and `fcm_token_encrypted` (never rely on `ON DELETE CASCADE` for soft-deleted `user_profiles`).
5. Add `GIST` indexes for spatial columns and B-tree/composite indexes for foreign keys and filters.
6. Verify queries with `ST_IsValid`, `ST_DWithin(...::geography, ...)`, and `ST_Intersects(geometry, ST_MakeEnvelope(...))`.

## Security & Privacy Constraints
- Load `DATABASE_URL`, `DATABASE_USERNAME`, `DATABASE_PASSWORD` strictly from environment variables.
- Never allow direct PostgreSQL connections from Flutter or Web Admin.
- Follow account deletion anonymisation rules in `DATABASE_DESIGN.md` (soft-delete `user_profiles`, scrub PII, revoke `refresh_tokens`).

## Failure & Edge Cases
- Never store `'outdated'` in `footpath_status` or `accessibility_status` (freshness is computed from `observed_at`).
- Missing OSM tags must default to `'unknown'` or `'not_mapped'`, never `'absent'`. Preserve `wheelchair=limited` in `wheelchair_access` (never `'conflicting'`).
- Use `geometry(MultiLineString, 4326)` for area-clipped `roads.geometry`, `geometry(LineString, 4326)` for `road_segments.geometry`, `NOT NULL` `osm_way_id` / `osm_node_id` with composite `UNIQUE (pilot_area_id, osm_way_id)` on `roads` and `UNIQUE (pilot_area_id, osm_node_id)` + mandatory `pilot_area_id` on `crossings`, `is_active` across all 4 OSM baseline tables (`roads`, `road_segments`, `pedestrian_segments`, `crossings`), and area-scoped `source_segment_key`/`source_ped_key`. Public queries filter `is_active = true`.
- Separate `source_modified_at`, `retrieved_at`, and nullable `observed_at` in `infrastructure_observations`.
- `user_reports.status` must include `'draft'` and `'withdrawn'`.

## Testing & Validation Requirements
- Documentation phase: `python -m pip install -r tools/documentation-validation/requirements.txt`, then `python tools/documentation-validation/validate_docs.py`.
- Post-approval: Flyway clean-migrate tests, constraint tests, `ST_IsValid` checks, and spatial query tests.

## Completion Checklist
- [ ] All 26 tables synchronized between YAML and Markdown.
- [ ] Every FK target and `ON DELETE` behaviour defined.
- [ ] `EPSG:4326` and `GIST` indexes defined on all spatial columns.
- [ ] Retention and PII deletion policies documented.

## Related Skills
`streetlens-geospatial-data`, `streetlens-springboot-backend`, `streetlens-security-privacy`, `streetlens-testing`.

## Prohibited Actions
- Never use Supabase PostgreSQL or Firebase databases.
- Never alter production schema manually outside Flyway.
- Never create SQL migration files before explicit Phase 3 approval.
