# StreetLens — Acceptance Criteria

Every MVP feature must satisfy these verifiable criteria before release (verified only after Phase 3 approval):

## AC-01: Guest Exploration Without Login or GPS (`GEO-001`, `GEO-002`, `MAP-001`)
- **Given** a fresh install with no account and denied location permission,
- **When** the user selects "Thoraipakkam" manually,
- **Then** Explore calls `GET /api/v1/areas/thoraipakkam/streets` (`GEO-08`) and renders paginated streets and map layers without prompting for login or GPS.

## AC-02: Separate Evidence Status & Freshness (`MAP-002`)
- **Given** a road segment with no `wheelchair` or `tactile_paving` tags in OSM,
- **When** the user views Street Detail (`S-07`),
- **Then** the UI displays evidence status `unknown` or `not_mapped` (never `present` or `absent`), `wheelchairAccess` (`limited` never mapped to `conflicting`), freshness state (`current`, `aging`, `stale`, `unknown`) derived solely from nullable `observedAt` (never disguising `sourceModifiedAt` as field verification), source (`OpenStreetMap contributors`), and `retrievedAt`.

## AC-03: Authentication & RS256 Session Security (`AUTH-001`, `AUTH-002`, `AUTH-003`, `SEC-001`)
- **Given** a missing, invalid, non-RS256, wrong-audience, or expired JWT,
- **When** a client calls any protected endpoint (e.g., `POST /api/v1/reports`),
- **Then** Spring Security returns `401 Unauthorized` and no mutation occurs.
- **And** reusing a rotated refresh token revokes the entire `family_id` and returns `401 Unauthorized`.

## AC-04: Draft-First Reporting, Cloudinary Verification & Ownership (`RPT-001`, `RPT-08`)
- **Given** an authenticated user creates a report via `POST /api/v1/reports`,
- **Then** it is created with status `draft` and does **not** appear in the moderation queue.
- **When** the user attaches 0–3 optional photos via `media/sign` -> Cloudinary -> `media` (sending only `cloudinaryPublicId`),
- **Then** Spring Boot independently verifies the asset with Cloudinary before attaching it.
- **When** the user calls `POST /api/v1/reports/{id}/submit` (`RPT-08`),
- **Then** status transitions atomically `draft` -> `pending` and a `report_status_history` row is recorded.
- **When** User B attempts to access/edit/delete/sign/submit User A's report,
- **Then** the backend returns `403 Forbidden`.

## AC-05: Owner Report Detail, Pending Edit Prohibition & Explicit Withdrawal (`RPT-002`, `RPT-09`)
- **Given** a user views their own report via `GET /api/v1/reports/{id}`,
- **Then** the response returns `ReportDetailResponse` (`media[]`, `statusHistory[]`, no moderator-only fields).
- **Given** a user's own `draft` report,
- **When** the user calls `PATCH /api/v1/reports/{id}` or `DELETE /api/v1/reports/{id}`,
- **Then** the edit returns `200` and the delete returns `204` (`Draft deleted`).
- **Given** a user's own `pending` report,
- **When** the user calls `PATCH /api/v1/reports/{id}` or `DELETE /api/v1/reports/{id}`,
- **Then** the backend rejects the request with `409 Conflict`.
- **When** the user calls `POST /api/v1/reports/{id}/withdraw` (`RPT-09`),
- **Then** status transitions `pending` -> `withdrawn`, `report_status_history` records the transition, and the report is removed from the active moderation queue.

## AC-06: Moderation State Transitions & Audit Trail (`MOD-001`, `ADM-001`)
- **Given** a `pending` report,
- **When** a Moderator approves it (`MOD-03`), rejects it with mandatory `reason` (`MOD-04`), or flags it with mandatory `reason` (`MOD-05`),
- **Then** `moderation_actions`, `report_status_history`, and `audit_logs` rows are written, and only `approved` reports appear on `GET /api/v1/map/geojson` and `GET /api/v1/streets/{id}`.
- **And** a `rejected` or `withdrawn` report cannot be approved (`409 Conflict`).

## AC-07: Data Pipeline Independence & Honesty (`DATA-001`)
- **Given** an empty `user_reports` table,
- **When** the Python OSM collector and importer run for the 5 OMR pilot areas,
- **Then** `pilot_areas`, `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `infrastructure_observations`, `collection_runs`, and `data_quality_metrics` are populated with valid `EPSG:4326` geometries without overwriting any `user_reports`.

## AC-08: Account Deletion (`USR-001`)
- **Given** an authenticated user calls `DELETE /api/v1/users/me`,
- **Then** `user_profiles` is soft-deleted/anonymized, all `refresh_tokens` are revoked, `audit_logs` records the deletion, and Firebase identity is deleted if present.

## AC-09: Brevo Transactional Email OTP & Quota Reservation (`EMAIL-001`)
- **Given** a user requests or resends an Email OTP,
- **Then** Spring Boot validates explicitly configured `BREVO_QUOTA_TIMEZONE` at startup (**fail-fast** on missing/placeholder/invalid `ZoneId`; no implicit UTC default), atomically reserves quota in `email_daily_usage` (pessimistic reservations aligned to Brevo `Settings > General`, protecting OTP headroom over optional lifecycle emails; known pre-acceptance rejections release capacity; ambiguous timeouts/`5xx` retain reservation; `duplicate_parameter` never double-counts; lifecycle deferral never burns `attempts`; retries across a quota-day boundary reserve against the new day), keeps `300/day` separate from API throughput limits, sends via bounded synchronous `POST https://api.brevo.com/v3/smtp/email` (`api-key` header), stores **zero** raw/encrypted OTP material in DB/logs/outbox, and always returns `202 Accepted` (anti-enumeration).

## AC-10: Persistent In-App Notifications, Opt-In Preferences & FCM Delivery (`NOTIF-001`, `NOTIF-002`)
- **Given** a valid report state transition (`RPT-08`, `MOD-03`..`MOD-07`) commits,
- **Then** a persistent `notifications` row and outbox jobs commit atomically (owner `RPT-09` withdrawal produces no notification; rolled-back transitions produce **zero** rows).
- **And** `pushEnabled` and `emailReportsEnabled` both default to `false` (explicit opt-in; guests are never prompted).
- **And** push fanout expands strictly to devices passing all 5 checks (`account_status == 'active'`, `push_enabled == true`, `is_active == true`, **`permission_status == 'granted'`**, matching `user_id`); `unknown`/`denied` devices receive no delivery jobs while PostgreSQL `S-11` history remains accessible.
- **And** per-device `notification_deliveries` retries only failed devices using leases + `claim_token`, deactivates & wipes `fcm_token_hash`/`fcm_token_encrypted` **only** on `UNREGISTERED` (never blindly on `INVALID_ARGUMENT`), prevents duplicate foreground/background displays, and sends minimal non-sensitive payload IDs only.

## AC-11: Logout, Re-Registration, Key Versioning & Soft-Delete Cleanup (`USR-001`, `NOTIF-002`)
- **Given** User A logs out (`AUTH-06` with `deviceRegistrationId` or `AUTH-07` `logout-all`) or deletes their account (`DELETE /api/v1/users/me`),
- **Then** `device_registrations` are explicitly revoked with **both** `fcm_token_hash = NULL` and `fcm_token_encrypted = NULL`, pending deliveries move to `skipped`, and (on delete) preferences reset to `false`/`false`, `notifications` are purged, `email_outbox.payload_json` is scrubbed, claimed-but-unsent workers re-check all 5 eligibility rules and skip (while explicitly noting already-in-flight external requests and already-accepted FCM messages cannot be recalled by a DB transaction), and Firebase Auth deletion executes **after commit**. (`logout-all` preserves account-level `notification_preferences`.)
- **And** after legitimate revocation, User B can register the same device token as a brand-new row (no prior delivery history transferred); no new delivery attempt intentionally starts using the revoked registration; if User B attempts to register a token still active under User A, the API returns `409 Conflict` (`DEVICE_TOKEN_CONFLICT`).
- **And** offline/failed logout never claims remote revocation occurred: it persists a non-secret `pending_device_cleanup` marker, wipes local auth/notification cache immediately, suppresses foreground local display, retries `FirebaseMessaging.instance.deleteToken()` on reconnect, and obtains a fresh token before a new account registers. Confirmed online logout (`204` + `deleteToken()`) is **not** described as an absolute zero-push guarantee because in-flight requests and FCM-accepted messages cannot be recalled.
- **And** HMAC fingerprint keys (`hmac_key_version`) and AES-256-GCM encryption keys (`encryption_key_version`) rotate independently with zero client exposure; during HMAC rotation overlap, `pg_advisory_xact_lock(DEVICE_REG_ROTATION_LOCK_ID)` + dual-version lookup prevents duplicate active rows for the same token.
