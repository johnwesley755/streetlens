# StreetLens — Database Design & Geospatial Model

**Canonical Schema Catalogue:** [database-schema-reference.yaml](database-schema-reference.yaml)  
**Engine:** Neon PostgreSQL + PostGIS (`EPSG:4326`) — *PostGIS availability & tier limits `NEEDS VERIFICATION`*  
**Migrations:** Flyway (proposed sequence below; no SQL migrations created yet); `spring.jpa.hibernate.ddl-auto=validate`  
**Timestamps:** All timestamps use UTC `timestamptz`.

---

## 1. Entity-Relationship Diagram

```mermaid
erDiagram
    pilot_areas ||--o{ roads : owns_clipped
    pilot_areas ||--o{ crossings : owns_directly
    roads ||--o{ road_segments : splits_into
    road_segments ||--o{ pedestrian_segments : has
    road_segments |o--o{ crossings : snaps_to
    road_segments ||--o{ infrastructure_observations : records
    data_sources ||--o{ infrastructure_observations : provides
    data_sources ||--o{ collection_runs : executes
    pilot_areas ||--o{ collection_runs : scopes
    collection_runs ||--o{ data_quality_metrics : computes
    pilot_areas ||--o{ data_quality_metrics : summarizes
    user_profiles ||--o{ user_roles : assigned
    roles ||--o{ user_roles : grants
    user_profiles ||--o{ refresh_tokens : owns
    refresh_tokens ||--o| refresh_tokens : replaced_by
    user_profiles ||--o{ user_reports : submits
    pilot_areas ||--o{ user_reports : locates
    road_segments ||--o{ user_reports : references
    user_reports ||--o{ report_media : attaches
    user_reports ||--o{ report_status_history : tracks
    user_reports ||--o{ moderation_actions : reviewed_by
    user_profiles ||--o{ moderation_actions : performs
    user_profiles ||--o{ audit_logs : triggers
```

---

## 2. Tables Overview (19 Tables)
Exact column types, nullability, defaults, PKs, FKs, `ON DELETE` rules, unique/check constraints, and indexes are canonically defined in [database-schema-reference.yaml](database-schema-reference.yaml).

### Identity & Security
1. **`user_profiles`** — Application-owned UUID identity (`id`). `firebase_uid` is nullable & UNIQUE (populated only for Google Sign-In). `email` is UNIQUE. `account_status` IN `('active','suspended','deleted')`. `preferred_area_id` -> `pilot_areas.id` (`ON DELETE SET NULL`).
2. **`roles`** — Canonical lookup (`'user'`, `'moderator'`, `'admin'`).
3. **`user_roles`** — Sole RBAC authorization authority. Composite PK `(user_id, role_id)`. `user_id` -> `user_profiles.id` (`ON DELETE CASCADE`); `role_id` -> `roles.id` (`ON DELETE RESTRICT`).
4. **`refresh_tokens`** — Opaque 256-bit refresh tokens stored as 64-char SHA-256 hex `token_hash` (UNIQUE). `family_id` groups rotation chains so reuse detection revokes the entire family. Self-referencing `replaced_by_token_id` -> `refresh_tokens.id` (`ON DELETE SET NULL`).
5. **`email_otp_challenges`** — Keyed **HMAC-SHA-256** `otp_hash` (`char(64)`), `attempts` (`0..5`), `expires_at`, `consumed_at`. Indexed on `(email, created_at)` and `expires_at`.

### Geographic Baseline (Independent of User Reports)
6. **`pilot_areas`** — `boundary geometry(MultiPolygon, 4326)` with `GIST` index. Stores the **complete 2D `MultiPolygon`** (load into Shapely as `pilot_area_polygon`; do **not** confuse with Shapely's 1D `geometry.boundary` perimeter property).
7. **`roads`** — Area-clipped OSM road geometry stored as **`geometry(MultiLineString, 4326)`** with `GIST` index so clipped ways producing multiple disconnected line components are preserved without loss. **`osm_way_id` is `NOT NULL`** with composite **`UNIQUE (pilot_area_id, osm_way_id)`** (chosen over global unique so arterial ways like OMR crossing multiple pilot areas are never silently reassigned to another area), `is_active` (`boolean`, default `true`), `pilot_area_id` -> `pilot_areas.id` (`ON DELETE RESTRICT`).
8. **`road_segments`** — Latest reconciled individual `LineString` segment (`geometry(LineString, 4326)` with `GIST` index) extracted from parent `roads.geometry`, with area-scoped deterministic `source_segment_key` (`osm:{pilot_area_slug}:{osm_way_id}:seg:{geom_hash12}`, `UNIQUE`) and `is_active` flag. `footpath_status` and `accessibility_status` CHECK IN `('present','absent','unknown','not_mapped','conflicting')` (never `'outdated'`). `wheelchair_access` DEFAULT `'not_mapped'` CHECK IN `('yes','limited','no','unknown','not_mapped')` preserves OSM `wheelchair=limited` honestly (`accessibility_status = 'unknown'`; never `conflicting`).
9. **`pedestrian_segments`** — Deterministic `source_ped_key` (`{source_segment_key}:ped:{side}`, `UNIQUE`), `is_active`, `side` IN `('left','right','both','unknown')`, `surface`, `width_meters`, `kerb_type`, `tactile_paving`, `lit`, `geometry geometry(LineString, 4326)` with `GIST` index.
10. **`crossings`** — Direct **`pilot_area_id`** (`uuid NOT NULL`, FK -> `pilot_areas.id`, `ON DELETE RESTRICT`) so area ownership and deactivation scope remain unambiguous even when `road_segment_id IS NULL`. **`osm_node_id` is `NOT NULL`** with composite **`UNIQUE (pilot_area_id, osm_node_id)`**, `is_active` (`boolean`, default `true`), optional `road_segment_id` -> `road_segments.id` (`ON DELETE SET NULL`), `crossing_type`, `tactile_paving`, `kerb`, `geometry geometry(Point, 4326)` with `GIST` index.
11. **`infrastructure_observations`** — **Immutable historical observations** storing `source_id`, `attribute`, `value`, optional `raw_tags` (`jsonb`), `source_modified_at` (OSM element modification timestamp — NOT proof of physical field inspection), nullable `observed_at` (actual field observation timestamp when independently available), and `retrieved_at` (StreetLens fetch timestamp).

### Community Reporting & Moderation
12. **`user_reports`** — Kept strictly separate from OSM tables so pipeline re-imports never overwrite user reports. `status` CHECK IN `('draft','pending','approved','rejected','flagged','resolved','expired','withdrawn')`. `location geometry(Point, 4326)` with `GIST` index. `version` supports optimistic concurrency locking.
13. **`report_media`** — `cloudinary_public_id` UNIQUE (prevents duplicate attachment), `mime_type` IN `('image/jpeg','image/png','image/webp')`, `size_bytes` (`1..5242880`). `report_id` -> `user_reports.id` (`ON DELETE CASCADE`).
14. **`report_status_history`** — Append-only timeline of all transitions (`draft`, `pending`, `approved`, `rejected`, `flagged`, `resolved`, `expired`, `withdrawn`).
15. **`moderation_actions`** — Immutable moderator/admin action log (`approve`, `reject`, `flag`, `resolve`, `expire`).

### Pipeline & Operations
16. **`data_sources`** — Source registry (`name`, `license`, `base_url`).
17. **`collection_runs`** — Pipeline execution history (`running`, `success`, `partial`, `failed`).
18. **`data_quality_metrics`** — Per-area coverage summary per collection run (`mapped_footpath_pct` `0..100`).
19. **`audit_logs`** — Immutable security, moderation, role-change, and account-deletion log (`metadata jsonb`).

---

## 3. PostGIS Spatial Queries (`EPSG:4326`)
- **Distance queries (meters):** Cast to `::geography` (e.g., `ST_DWithin(location::geography, ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography, 50)` for the 50m duplicate-report check).
- **Map viewport bounding box:** `ST_Intersects(geometry, ST_MakeEnvelope(:minLon, :minLat, :maxLon, :maxLat, 4326))` (uses `GIST` indexes).
- **Geometry validity:** All ingested geometries must pass `ST_IsValid(geometry)` before insert/update.
- **Public query filtering:** Public geography and map endpoints (`GEO-01`..`GEO-08`) filter `is_active = true` on `roads`, `road_segments`, `pedestrian_segments`, and `crossings` so soft-deactivated OSM records stay hidden from the map while preserving historical `user_reports` FK references.

---

## 4. Retention, Anonymisation & Proposed Flyway Order
- **Refresh tokens & OTP challenges:** Purge expired/consumed rows older than 30 days via scheduled cleanup job.
- **Report media:** Cascade-delete metadata when a `draft` is deleted; enqueue Cloudinary asset deletion asynchronously.
- **PII & account deletion:** Soft-delete `user_profiles` (`account_status='deleted'`, `deleted_at=now()`, overwrite `display_name='Deleted User'`, scrub `email` to anonymized tombstone), revoke all `refresh_tokens`, delete Firebase user if linked, retain anonymized `user_reports` only if needed for public history.
- **Audit logs:** Retain append-only (minimum 1 year recommended; legal retention period `NEEDS VERIFICATION`).
- **Proposed Flyway sequence (NOT yet created):**
  1. `V1__enable_postgis_and_identity.sql` (`user_profiles`, `roles`, `user_roles`, `refresh_tokens`, `email_otp_challenges`)
  2. `V2__geographic_baseline.sql` (`pilot_areas`, `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `data_sources`, `infrastructure_observations`)
  3. `V3__reporting_and_moderation.sql` (`user_reports`, `report_media`, `report_status_history`, `moderation_actions`)
  4. `V4__pipeline_and_audit.sql` (`collection_runs`, `data_quality_metrics`, `audit_logs`)
  5. `V5__seed_roles_and_omr_areas.sql` (seed `user`, `moderator`, `admin` roles + 5 OMR pilot areas + `OpenStreetMap` source)
