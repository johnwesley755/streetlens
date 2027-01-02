# StreetLens — Data Flow & Integration

## 1. Google Sign-In Flow
`Flutter` -> `Firebase Auth (Google)` -> `Firebase ID Token` -> `POST /api/v1/auth/firebase-exchange` -> `Spring Boot (Firebase Admin SDK verifies token)` -> `RS256 Access JWT + opaque Refresh Token` -> `flutter_secure_storage`.

## 2. Email OTP Flow (Registration & Login)
`Flutter` -> `POST /api/v1/auth/otp/request` (`202 Accepted` anti-enumeration) -> `Spring Boot (HMAC-SHA-256 hash stored, atomic OTP quota reserved in email_daily_usage, bounded sync POST https://api.brevo.com/v3/smtp/email with api-key header — zero OTP in DB/outbox)` -> `User enters 6-digit OTP` -> `POST /api/v1/auth/otp/verify` (constant-time verify, max 5 attempts) -> `RS256 Access JWT + opaque Refresh Token`.

## 3. Refresh Token Rotation Flow
`Flutter Dio AuthInterceptor (401 single-flight lock)` -> `POST /api/v1/auth/refresh` -> `Spring Boot (SELECT FOR UPDATE on SHA-256 hash; reuse revokes family_id)` -> `New RS256 Access JWT + New Refresh Token` -> Retry queued requests.

## 4. Draft-First Report & Cloudinary Signed Upload Flow
1. `Flutter` -> `POST /api/v1/reports` -> creates `user_reports` with `status = 'draft'` (invisible to moderation).
2. *(Optional edit/delete)* `PATCH /api/v1/reports/{id}` or `DELETE /api/v1/reports/{id}` (`draft` only).
3. *(Optional, 0–3 photos)* `POST /api/v1/reports/{id}/media/sign` -> Spring Boot verifies ownership & `draft` status, returns signed upload params (`folder = streetlens/reports/{reportId}`).
4. `Flutter` uploads image directly to Cloudinary.
5. `Flutter` -> `POST /api/v1/reports/{id}/media` sending **only** `{ "cloudinaryPublicId": "..." }` -> Spring Boot **independently verifies** asset with Cloudinary server-side credentials (folder, existence, MIME `JPEG/PNG/WebP`, size <= 5 MB, duplicate check) and saves `report_media`.
6. `Flutter` -> `POST /api/v1/reports/{id}/submit` -> atomically transitions `draft` -> `pending`, appends `report_status_history`, makes report visible to moderation.
7. *(Optional withdrawal while pending)* `POST /api/v1/reports/{id}/withdraw` -> transitions `pending` -> `withdrawn`, appends `report_status_history`.

## 5. Persistent Notification, FCM Push & Brevo Lifecycle Email Flow (At-Least-Once)
1. **Atomic Event Creation (Zero External Calls):** Valid report state transition (`RPT-08`, `MOD-03`..`MOD-07`) commits atomically inside **one** PostgreSQL transaction with `report_status_history`, `moderation_actions`, `notifications` (`dedup_key` unique), `notification_outbox`, and (when `email_reports_enabled = true`) `email_outbox` (`idempotency_key` UUID v4). Owner `pending -> withdrawn` (`RPT-09`) generates no notification.
2. **Stage A — Pure DB Fanout Expansion (`notification_outbox`, NO lease columns):**
   - Select `status = 'pending'` parent jobs using `FOR UPDATE SKIP LOCKED`.
   - Inside **one short DB transaction** (zero HTTP calls), evaluate **all 5 eligibility rules**: `user_profiles.account_status == 'active'`, `notification_preferences.push_enabled == true`, `device_registrations.is_active == true`, **`device_registrations.permission_status == 'granted'`** (never `unknown`/`denied`), and `device_registrations.user_id == notification.user_id`.
   - Insert all eligible per-device `notification_deliveries` rows (`ON CONFLICT (dedup_key) DO NOTHING`) and mark `notification_outbox.status = 'expanded'` (or `'skipped'` if ineligible / zero granted devices) in the **same transaction**. A crash/rollback leaves the parent `'pending'` with zero partial delivery rows.
3. **Stage B — Per-Device FCM Delivery (`notification_deliveries`, Lease + Fencing):**
   - Short claim tx (`FOR UPDATE SKIP LOCKED`): claim `pending` or lease-expired `processing` rows by setting `status = 'processing'`, `claim_token = gen_random_uuid()`, `lease_expires_at = now() + interval '2 minutes'`, incrementing `attempts`.
   - **Outside DB tx:** re-check all 5 eligibility rules, decrypt token using row's `encryption_key_version`, and call **FCM HTTP v1** (minimal `notification` + `data` IDs).
   - Short finalize tx guarded by `WHERE id = :id AND claim_token = :token`: mark `'sent'` (`fcm_message_id`), `'skipped'` (ineligible/revoked/deleted), retry `'pending'` with jittered backoff, or `'dead_letter'` (max 5 attempts -> ops alert). Deactivate device (`is_active = false`, `revoked_at = now()`, `fcm_token_hash = NULL`, `fcm_token_encrypted = NULL`) **only** on `UNREGISTERED`; inspect `INVALID_ARGUMENT` payload errors before touching device rows. Partial multi-device failures retry **only** failed devices — already-`'sent'` devices are never re-sent.
4. **Stage C — Lifecycle Email Delivery (`email_outbox`, Lease + Fencing + Quota):**
   - Short claim tx (`FOR UPDATE SKIP LOCKED`): set `status = 'processing'`, `claim_token`, `lease_expires_at`.
   - **Outside DB tx:** re-check `account_status == 'active'` and `email_reports_enabled == true`; reserve quota in `email_daily_usage` (aligned to `BREVO_QUOTA_TIMEZONE` matching Brevo `Settings > General`; pessimistic reservation; defer lifecycle sends to next quota day **without** burning `attempts` when `otp_count + lifecycle_count >= BREVO_DAILY_LIMIT - BREVO_OTP_RESERVED_DAILY`; reuse existing `quota_reserved_date` on same-day retries).
   - Call **Brevo** `POST https://api.brevo.com/v3/smtp/email` with `headers.idempotencyKey` (UUID v4, 30-min TTL). Known pre-acceptance rejections (`400`/`401`/`403`/`429`) release reservation; ambiguous timeouts/`5xx` keep reservation consumed; `duplicate_parameter` within 30 min marks `'sent'` without double-counting. **At-least-once semantics:** do **not** claim exactly-once delivery on ambiguous timeouts exceeding the 30-min idempotency window. Finalize guarded by `claim_token`; max 5 attempts -> `dead_letter` + ops alert.
5. **Logout & Soft-Delete Cleanup:** `POST /auth/logout` (with optional `deviceRegistrationId`) atomically revokes refresh family + owned device (`fcm_token_hash = NULL`, `fcm_token_encrypted = NULL`, pending deliveries `'skipped'`). `POST /auth/logout-all` revokes all refresh families + all active devices + pending deliveries (preserving preferences). `DELETE /api/v1/users/me` performs full soft-delete cleanup and triggers Firebase Auth user deletion **after commit**.

## 6. Independent OSM Baseline Data Flow
`Python Pipeline (OSMnx + Overpass + GeoPandas + Shapely + Psycopg)` -> clips ways against the full 2D `pilot_area_polygon` loaded from DB column `pilot_areas.boundary` via `shapely.intersection(road_geom, pilot_area_polygon)` (never Shapely `.boundary` perimeter; `roads.geometry` as `MultiLineString`, `road_segments.geometry` as `LineString`, handling `GeometryCollection` linear extraction and skipping empty/0D touches; shared-boundary tie-break = smallest `slug`), validates `EPSG:4326` geometries -> idempotent **area-scoped** upsert with `NOT NULL` OSM IDs using composite `UNIQUE (pilot_area_id, osm_way_id)` / `(pilot_area_id, osm_node_id)` and deterministic `osm:{pilot_area_slug}:{osm_way_id}:seg:{geom_hash12}` / `source_ped_key` (never reassigns `pilot_area_id`) -> soft-deactivates vanished records for that `pilot_area_id` (`is_active = false`) **only after all 4 complete-snapshot gate conditions pass** inside one transaction (rejects HTTP `200` Overpass `"remark"` errors and aborts deactivation if `skipped_invalid_count > 0`) -> records `collection_runs` + `data_quality_metrics` (never overwrites `user_reports`).
