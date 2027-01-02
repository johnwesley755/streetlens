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
    user_profiles ||--o{ device_registrations : registers
    user_profiles ||--o| notification_preferences : configures
    user_profiles ||--o{ notifications : receives
    user_reports |o--o{ notifications : triggers
    report_status_history |o--o{ notifications : identifies
    notifications ||--o| notification_outbox : fans_out
    notification_outbox ||--o{ notification_deliveries : dispatches
    device_registrations ||--o{ notification_deliveries : targets
    notifications |o--o{ email_outbox : queues_email
    user_profiles ||--o{ email_outbox : owns_email
```

---

## 2. Tables Overview (26 Tables)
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

### Notifications, Device Registrations & Outbox (Planned `V6` — NOT yet created)
20. **`device_registrations`** — Multi-device FCM registration tokens owned by `user_profiles.id`. Stores nullable keyed **HMAC-SHA-256** `fcm_token_hash` (protected by partial unique index `uq_device_reg_active_token_hash` **`WHERE is_active = true AND fcm_token_hash IS NOT NULL`** so revoked rows never block future registration by another account), **`hmac_key_version`** (`smallint NOT NULL DEFAULT 1`, rotated independently of encryption; during rotation overlap, `POST /notifications/devices` and the re-key job serialize under `pg_advisory_xact_lock(DEVICE_REG_ROTATION_LOCK_ID)` and check both current and previous key candidates because the same token produces distinct hashes under different keys), nullable **AES-256-GCM** `fcm_token_encrypted`, `encryption_key_version` (`smallint NOT NULL DEFAULT 1`), `platform` (`android`/`ios`), `app_version`, `permission_status` (`granted`/`denied`/`unknown` — only `granted` receives pushes), `is_active`, `last_seen_at`, and `revoked_at`. On revocation/logout/soft-delete/`UNREGISTERED`, both `fcm_token_hash` and `fcm_token_encrypted` are set to `NULL` and pending deliveries are marked `'skipped'`. Raw tokens are never returned in list responses or logs. Old delivery history stays bound to the prior revoked `device_id` and is never transferred to a new owner.
21. **`notification_preferences`** — Per-user opt-in controls (`user_id` PK/FK): `push_enabled` (`boolean`, **DEFAULT `false`**) and `email_reports_enabled` (`boolean`, **DEFAULT `false`**). No toggle exists for mandatory OTP/security emails. Preserved across `logout-all`; reset on account deletion.
22. **`notifications`** — Persistent PostgreSQL in-app notification history (**source of truth**; FCM is delivery-only; remains accessible regardless of OS push permission). Stores `event_type` IN `('report_submitted','report_approved','report_rejected','report_flagged','report_resolved','report_expired')`, `report_id`, `status_history_id`, safe `title`/`body`, `dedup_key` (`UNIQUE`), and nullable `read_at`. Indexed on `(user_id, created_at)` and `(user_id, read_at)` for fast pagination and unread badge counts.
23. **`notification_outbox`** — One logical push fanout job per notification (`pending`/`expanded`/`skipped`, `dedup_key` `UNIQUE`), created atomically inside the report transition transaction. Pure DB expansion stage (`FOR UPDATE SKIP LOCKED`, **no persistent lease columns needed**, zero external HTTP calls) expands only to eligible devices (`account_status='active'`, `push_enabled=true`, `is_active=true`, `permission_status='granted'`, matching `user_id`) and marks `'expanded'` in the same transaction.
24. **`notification_deliveries`** — **Per-device** FCM push delivery tracker (`outbox_id`, `device_id`, `dedup_key` `UNIQUE`, `status` IN `('pending','processing','sent','dead_letter','skipped')`, `attempts` `0..5`, `next_attempt_at`, `lease_expires_at`, fencing `claim_token`, `fcm_message_id`, `last_error_code`). Ensures partial multi-device failures retry **only** failed devices.
25. **`email_outbox`** — Transactional outbox for **non-OTP report lifecycle emails only** (never stores plaintext or encrypted OTP material). Stores `idempotency_key` (`uuid UNIQUE`, sent as Brevo `headers.idempotencyKey`, 30-min TTL), `dedup_key` (`UNIQUE`), `quota_reserved_date` (`date nullable`, prevents double-counting same-day retries), non-sensitive `payload_json` (scrubbed on soft-delete), lease/fencing columns, `provider_message_id`, and `last_error_code`.
26. **`email_daily_usage`** — Atomic daily quota ledger (`usage_date` PK computed in explicitly configured **`BREVO_QUOTA_TIMEZONE`** matching Brevo `Settings > General`; **fail-fast startup validation with NO implicit UTC default**). Counters represent **pessimistic reserved send attempts** covering **all** Brevo transactional sends (OTP + lifecycle) so mandatory OTP emails retain reserved headroom (`BREVO_OTP_RESERVED_DAILY=50`) within the 300/day free plan.

---

## 3. PostGIS Spatial Queries (`EPSG:4326`)
- **Distance queries (meters):** Cast to `::geography` (e.g., `ST_DWithin(location::geography, ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography, 50)` for the 50m duplicate-report check).
- **Map viewport bounding box:** `ST_Intersects(geometry, ST_MakeEnvelope(:minLon, :minLat, :maxLon, :maxLat, 4326))` (uses `GIST` indexes).
- **Geometry validity:** All ingested geometries must pass `ST_IsValid(geometry)` before insert/update.
- **Public query filtering:** Public geography and map endpoints (`GEO-01`..`GEO-08`) filter `is_active = true` on `roads`, `road_segments`, `pedestrian_segments`, and `crossings` so soft-deactivated OSM records stay hidden from the map while preserving historical `user_reports` FK references.

---

## 4. Retention, Anonymisation & Proposed Flyway Order
- **Refresh tokens & OTP challenges:** Purge expired/consumed rows older than 30 days via scheduled cleanup job.
- **Notifications, devices & outboxes:** Retain `notifications` for 180 days (or purge on account deletion); purge revoked/inactive `device_registrations` after 30 days; purge `sent` `notification_deliveries`/`email_outbox` rows after 30 days and `dead_letter` rows after 90 days; retain `email_daily_usage` for 90 days.
- **Report media:** Cascade-delete metadata when a `draft` is deleted; enqueue Cloudinary asset deletion asynchronously.
- **PII & account deletion (Soft-Delete — `ON DELETE CASCADE` Does NOT Fire):** Inside a single transaction for `DELETE /api/v1/users/me`:
  1. Soft-delete & anonymize `user_profiles` (`account_status='deleted'`, `deleted_at=now()`, overwrite `display_name='Deleted User'`, scrub `email` to anonymized tombstone).
  2. Revoke all `refresh_tokens`.
  3. Explicitly revoke all `device_registrations` (`is_active=false`, `revoked_at=now()`, set `fcm_token_hash = NULL`, `fcm_token_encrypted = NULL`).
  4. Reset `notification_preferences` (`push_enabled=false`, `email_reports_enabled=false`).
  5. Hard-delete the user's `notifications` rows (unless legally required to keep anonymized aggregates).
  6. Scrub `email_outbox.payload_json = NULL` and transition all `pending`/`processing` `email_outbox` and `notification_deliveries` rows for that user to `'skipped'` (in-flight workers **re-check `account_status == 'active'`** before calling external providers).
  7. Write immutable `audit_logs` entry.
  8. **After commit (never inside the DB transaction):** trigger durable/retryable Firebase Auth user deletion via Admin SDK if linked.
- **Audit logs:** Retain append-only (minimum 1 year recommended; statutory applicability under DPDP Rules 2025 & CERT-In 2022 `NEEDS QUALIFIED LEGAL REVIEW`).
- **Proposed Flyway sequence (NOT yet created):**
  1. `V1__enable_postgis_and_identity.sql` (`user_profiles`, `roles`, `user_roles`, `refresh_tokens`, `email_otp_challenges`)
  2. `V2__geographic_baseline.sql` (`pilot_areas`, `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `data_sources`, `infrastructure_observations`)
  3. `V3__reporting_and_moderation.sql` (`user_reports`, `report_media`, `report_status_history`, `moderation_actions`)
  4. `V4__pipeline_and_audit.sql` (`collection_runs`, `data_quality_metrics`, `audit_logs`)
  5. `V5__seed_roles_and_omr_areas.sql` (seed `user`, `moderator`, `admin` roles + 5 OMR pilot areas + `OpenStreetMap` source)
  6. `V6__notifications_and_devices.sql` (`device_registrations`, `notification_preferences`, `notifications`, `notification_outbox`, `notification_deliveries`, `email_outbox`, `email_daily_usage`)
