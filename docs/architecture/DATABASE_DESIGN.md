# StreetLens — Database Design (Neon PostgreSQL + PostGIS)

## 1. Core Tables (Application-Owned, Flyway-Managed)

### Geographic & Provenance
1. `pilot_areas`: `id` (uuid PK), `slug` (unique), `name`, `city`, `boundary` (`geometry(MultiPolygon, 4326)` GIST), `is_active`, `created_at`.
2. `roads`: `id` (uuid PK), `pilot_area_id` (FK), `osm_way_id` (unique), `name`, `highway_type`, `geometry` (`geometry(LineString, 4326)` GIST), `last_synced_at`.
3. `road_segments`: `id` (uuid PK), `road_id` (FK), `geometry` (`geometry(LineString, 4326)` GIST), `length_meters`, `footpath_status`, `accessibility_status`, `last_updated_at`.
4. `pedestrian_segments`: `id` (uuid PK), `road_segment_id` (FK), `side`, `surface`, `width_meters`, `kerb_type`, `tactile_paving`, `lit`, `geometry` (`geometry(LineString, 4326)` GIST).
5. `crossings`: `id` (uuid PK), `road_segment_id` (FK), `osm_node_id` (unique), `crossing_type`, `tactile_paving`, `kerb`, `geometry` (`geometry(Point, 4326)` GIST).
6. `infrastructure_observations`: `id`, `road_segment_id` (FK), `source_id` (FK), `attribute`, `value`, `confidence`, `observed_at`.
7. `data_sources`, `collection_runs`, `source_observations`, `data_quality_metrics`: Provenance and coverage tracking.

### Identity & Authorization (Application-Owned, Linked to Firebase UID)
11. `user_profiles`: `id` (uuid PK), `firebase_uid` (varchar(128), UNIQUE, nullable for Email OTP users), `email` (varchar(255), UNIQUE, NOT NULL), `display_name` (varchar(80), NOT NULL), `account_status` (`active|suspended|deleted`), `preferred_area_id` (FK), `created_at`, `updated_at`, `deleted_at`.
12. `roles`: `id` (uuid PK), `name` (`user|moderator|admin`, UNIQUE).
13. `user_roles`: `user_id` (FK), `role_id` (FK), `assigned_by`, `assigned_at`, PK `(user_id, role_id)`.
14. `refresh_tokens`: `id` (uuid PK), `user_id` (FK), `token_hash` (varchar(64), UNIQUE, SHA-256), `expires_at`, `revoked_at`, `replaced_by_token_id`, `created_at`.
15. `email_otp_challenges`: `id` (uuid PK), `email` (varchar(255)), `otp_hash` (varchar(128)), `attempts` (int, default 0), `expires_at`, `consumed_at`, `created_at`.

### Reporting, Moderation & Audit
16. `user_reports`: `id` (uuid PK), `user_id` (FK), `pilot_area_id` (FK), `road_segment_id` (FK), `category`, `description`, `status` (`pending|approved|rejected|flagged|resolved|expired`), `location` (`geometry(Point, 4326)` GIST), `created_at`, `updated_at`.
17. `report_media`: `id` (uuid PK), `report_id` (FK), `cloudinary_public_id` (varchar(255), UNIQUE), `secure_url` (text), `mime_type`, `size_bytes`, `created_at`.
18. `report_status_history`, `moderation_actions`, `audit_logs`.
