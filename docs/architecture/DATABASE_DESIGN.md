# StreetLens — Database Design & Geospatial Model (Phase 2.1)

**Engine:** Neon PostgreSQL 16 + PostGIS (`NEEDS VERIFICATION` on target Neon tier)  
**Migrations:** Flyway (`V1__init_schema.sql` .. `V6__audit_and_indexes.sql`), `spring.jpa.hibernate.ddl-auto=validate`

## 1. Identity & Token Tables
- **`user_profiles`**: `id` (`uuid` PK), `firebase_uid` (`varchar(128)` UNIQUE, nullable), `email` (`varchar(255)` UNIQUE NOT NULL), `display_name` (`varchar(80)` NOT NULL), `account_status` (`varchar(24)` CHECK IN `('active','suspended','deleted')`), `preferred_area_id` (`uuid` FK -> `pilot_areas.id`), `created_at`, `updated_at`, `deleted_at`.
  - *Identity Rule:* Google Sign-In (`firebase_uid`) and Email OTP users map to `user_profiles.id` without auto-merging unverified accounts.
- **`roles`** (`id`, `name` UNIQUE) & **`user_roles`** (`user_id` FK, `role_id` FK, `assigned_by`, `assigned_at`, PK `(user_id, role_id)`).
- **`refresh_tokens`**: `id` (`uuid` PK), `user_id` (`uuid` FK), `family_id` (`uuid` NOT NULL), `token_hash` (`varchar(64)` UNIQUE NOT NULL), `expires_at` (`timestamptz` NOT NULL), `revoked_at` (`timestamptz`), `replaced_by_token_id` (`uuid`), `created_at`. Index on `(user_id, family_id)`.
- **`email_otp_challenges`**: `id` (`uuid` PK), `email` (`varchar(255)` NOT NULL), `otp_hash` (`varchar(128)` NOT NULL), `attempts` (`int` DEFAULT 0 CHECK `<= 5`), `expires_at`, `consumed_at`, `created_at`.

## 2. Geospatial Model (EPSG:4326, GiST Indexes)
- **`pilot_areas`**: `boundary` `geometry(MultiPolygon, 4326)` with `GIST` index.
- **`roads`**: `geometry` `geometry(LineString, 4326)` with `GIST` index, `osm_way_id` UNIQUE.
- **`road_segments`**: `geometry` `geometry(LineString, 4326)` with `GIST` index, `footpath_status`, `accessibility_status`, `last_updated_at`.
- **`pedestrian_segments`**: `geometry` `geometry(LineString, 4326)` with `GIST` index, `side`, `surface`, `width_meters`, `kerb_type`, `tactile_paving`, `lit`.
- **`crossings`**: `geometry` `geometry(Point, 4326)` with `GIST` index, `osm_node_id` UNIQUE.
- **`user_reports`**: `location` `geometry(Point, 4326)` with `GIST` index, `status` CHECK IN `('draft','pending','approved','rejected','flagged','resolved','expired','withdrawn')`.
- **Distance & BBox Queries:** Use `::geography` cast for meter-based `ST_DWithin` (e.g., 50m duplicate check) and `ST_Intersects(geometry, ST_MakeEnvelope(minLon, minLat, maxLon, maxLat, 4326))` for map viewport.
