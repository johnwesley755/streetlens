# StreetLens — Authentication & Authorization Specification

**Status:** Authoritative (Phase 3 blocked pending product-owner approval)

---

## 1. Five Distinct Credentials
1. **Google OAuth Credentials:** Managed by Google/Firebase SDK on device; never sent to the StreetLens API.
2. **Firebase ID Token:** Signed JWT from Firebase Auth proving Google Sign-In identity. Sent *once* to `POST /api/v1/auth/firebase-exchange`. Never sent on normal business API calls.
3. **Email OTP:** 6-digit `SecureRandom` code for registration and subsequent login. 10-minute TTL, max 5 failed attempts, 60-second resend cooldown, single-use, stored as keyed **HMAC-SHA-256** (`OTP_HMAC_SECRET`) with constant-time verification in `email_otp_challenges`. Sent *only* to `POST /api/v1/auth/otp/verify`.
4. **Application Access JWT:** **RS256 only** (RSA 2048-bit) JWT issued by Spring Boot (`iss=streetlens-api`, `aud=streetlens-api`, `sub=user_profiles.id`, required `jti`, `iat`, `exp`, 15-minute TTL). Sent on all protected APIs via `Authorization: Bearer <ACCESS_TOKEN>`.
5. **Refresh Token:** 256-bit cryptographically secure opaque random token, stored as a **SHA-256 hash** in PostgreSQL `refresh_tokens` with `family_id` for rotation and reuse detection (30-day TTL).

---

## 2. Authentication Flows

### 2.1 Google Sign-In (Firebase -> Application JWT)
1. Flutter initiates Google Sign-In via `firebase_auth` + `google_sign_in`.
2. Firebase returns a Firebase ID token.
3. Flutter calls `POST /api/v1/auth/firebase-exchange` with `{ "idToken": "<firebase_id_token>" }`.
4. Spring Boot verifies the token via Firebase Admin SDK (`FirebaseAuth.verifyIdToken(idToken)`).
5. Backend looks up `user_profiles` by `firebase_uid`; creates a new profile + default `user` role in `user_roles` if none exists.
6. Backend creates a new refresh token family and issues `{ accessToken, refreshToken, expiresInSeconds: 900 }`.
7. Flutter stores both tokens in `flutter_secure_storage`.

### 2.2 Email OTP (Registration & Login)
1. Client sends `POST /api/v1/auth/otp/request` (`email`, optional `displayName`).
2. Server enforces per-email/per-IP rate limits and 60-second cooldown, invalidates any prior active challenge for that email, generates a 6-digit `SecureRandom` OTP, computes HMAC-SHA-256 with `OTP_HMAC_SECRET`, stores in `email_otp_challenges`, reserves an OTP quota slot in `email_daily_usage`, dispatches via the **Brevo Transactional REST API** (`POST https://api.brevo.com/v3/smtp/email`, bounded synchronous delivery with 3s connect / 5s read timeout — raw OTP never persisted in DB/logs/outbox), and always returns `202 Accepted` (anti-enumeration; on transient provider failure the user retries via `/auth/otp/resend` after the 60s cooldown without leaking account existence).
3. Client submits `POST /api/v1/auth/otp/verify` (`email`, `otp`).
4. Server checks unexpired, unconsumed challenge and `attempts < 5`, verifies HMAC using `MessageDigest.isEqual`:
   - On mismatch: increments `attempts`; returns `400 Bad Request` (or `429` once exhausted).
   - On match: atomically sets `consumed_at`, resolves existing `user_profiles` by `email` (or creates a new profile + `user` role), issues RS256 Access JWT + Refresh Token.

### 2.3 Anti-Enumeration & Account Linking
- `POST /api/v1/auth/otp/request` and `/otp/resend` always return `202 Accepted` with a generic message regardless of whether the email exists.
- **No Silent Auto-Linking & Deterministic Email Collision:** `user_profiles.email` is `UNIQUE`. If Google Sign-In (`POST /api/v1/auth/firebase-exchange`) returns a verified email matching an existing `user_profiles.email` registered via Email OTP (`firebase_uid IS NULL`), Spring Boot **must NOT** silently merge accounts or create a duplicate row. It returns **`409 Conflict`** with error code `ACCOUNT_EMAIL_CONFLICT`, directing the user to sign in with Email OTP. Explicit authenticated account linking (verifying control of both identities) is deferred to **Post-MVP (Phase 2)**.

---

## 3. JWT Key Management & Rotation
- **Algorithm:** RS256 only (RSA 2048-bit).
- **Private Key:** `JWT_PRIVATE_KEY_BASE64` loaded exclusively in Spring Boot backend; never exposed to clients or committed to Git.
- **Public Key:** `JWT_PUBLIC_KEY_BASE64` used for verification.
- **Key Rotation:** Tag tokens with `kid` header in production; overlap old public key for at least 15 minutes (1 access-token TTL) during rotation.
- **Validation:** Verify RS256 signature, `iss == "streetlens-api"`, `aud == "streetlens-api"`, `exp > now`, `iat <= now`, `sub` is valid UUID, and `user_profiles.account_status == 'active'`.

---

## 4. Refresh Token Rotation, Reuse Detection & Logout
- On `POST /api/v1/auth/refresh`, Spring Boot runs inside a `@Transactional` block with row-level locking (`SELECT ... FOR UPDATE`) on the hashed token row:
  - If missing or expired: return `401 Unauthorized`.
  - If `revoked_at IS NOT NULL`: **reuse detected** -> revoke every token sharing `family_id`, write security audit event, return `401 Unauthorized`.
  - If active: revoke current row, insert new token row in the same `family_id`, set `replaced_by_token_id`, return new RS256 Access JWT + new opaque Refresh Token.
- **Concurrent Refresh in Flutter:** Dio `AuthInterceptor` uses a single-flight `Completer<void>` lock so simultaneous `401` responses trigger only **one** `POST /api/v1/auth/refresh` call; queued requests retry once with the new Access JWT.
- **Single-Device Logout (`POST /api/v1/auth/logout`):** Accepts `refreshToken` and optional `deviceRegistrationId`. Runs inside **one atomic transaction**: (1) revokes only the submitted refresh token's `family_id` (preserving reuse detection), and (2) when `deviceRegistrationId` is supplied, verifies ownership (`user_id = principal.id`; `403` otherwise), sets `is_active = false`, `revoked_at = now()`, `fcm_token_hash = NULL`, `fcm_token_encrypted = NULL`, and transitions eligible `pending`/`processing` `notification_deliveries` for that device to `'skipped'`. After receiving `204` confirmation (never claiming remote revocation without `204`), Flutter invokes `FirebaseMessaging.instance.deleteToken()` (wrapped in `try/catch`; requires network and throws `IOException: SERVICE_NOT_AVAILABLE` offline without auto-queuing).
- **Offline / Interrupted Logout Recovery (No Unauthenticated Revoke Endpoint):** If `POST /api/v1/auth/logout` fails/times out or `deleteToken()` fails:
  - Flutter persists a non-secret local `pending_device_cleanup` marker (`{ deviceRegistrationId, needsFcmTokenDelete: true, createdAt }`; zero JWTs/refresh tokens/raw FCM tokens), immediately clears `flutter_secure_storage` tokens + local notification cache + Firebase Auth session, suppresses foreground local notification display while signed out/pending cleanup, and informs the user that remote push detachment is pending connectivity (or can be forced via `logout-all` from another online device).
  - On reconnect/next launch, Flutter retries `deleteToken()` automatically (no StreetLens JWT needed; invalidating the old FCM token causes future sends to return `UNREGISTERED` and self-clean the server row). Before a **new account** registers on the same installation, Flutter completes `deleteToken()` + obtains a fresh `getToken()` so User B creates an isolated `device_registrations` row with zero transferred history. If an active collision ever reaches the backend, `409 DEVICE_TOKEN_CONFLICT` still prevents silent hijacking.
  - **Logout delivery-race boundary (online and offline):** Even after confirmed `204` logout + `deleteToken()`, StreetLens does **not** claim an absolute zero-push guarantee: **pending** deliveries are skipped; **claimed but not yet sent** deliveries re-check all 5 eligibility rules before calling FCM; **external FCM requests already in flight** may complete despite logout (DB transactions never stay open across HTTP calls); **messages already accepted by FCM** cannot be recalled (mitigated by minimal non-sensitive payloads); and **future delivery attempts** must never intentionally start using the revoked registration. While strictly offline, remote server revocation and FCM-server invalidation also cannot be guaranteed until connectivity returns (or the user invokes `logout-all` from another online device).
- **All-Session Logout (`POST /api/v1/auth/logout-all`):** Runs inside **one atomic transaction**: (1) revokes all `refresh_tokens` families for `user_id`, (2) revokes **all** active `device_registrations` for `user_id` (`is_active = false`, `revoked_at = now()`, `fcm_token_hash = NULL`, `fcm_token_encrypted = NULL`), and (3) transitions all `pending`/`processing` `notification_deliveries` for `user_id` to `'skipped'`. Account-level `notification_preferences` are **preserved**; subsequent logins re-register a fresh `device_registrations` row only after syncing OS permission.
- **Account Deletion (`DELETE /api/v1/users/me`):** Performs full soft-delete cleanup per `DATABASE_DESIGN.md` (including resetting preferences, purging `notifications`, scrubbing `email_outbox.payload_json`, and post-commit Firebase Auth deletion).

---

## 5. RBAC Permission Matrix & BOLA/IDOR Prevention
PostgreSQL `user_roles` is the **sole source of authorization authority**. Spring Security resolves roles from PostgreSQL on every request (short-lived cache invalidated on role mutation). JWT role claims must NOT be used for authorization; `GET /api/v1/users/me` returns `roles` solely for UI display.

| Capability / Endpoint Group | Guest | Registered User | Moderator | Administrator |
|---|---|---|---|---|
| System (`/health`, `/ready`, `/config`) | Allow | Allow | Allow | Allow |
| Public geography (`/areas*`, `/streets*`, `/segments*`, `/map/geojson`) | Allow | Allow | Allow | Allow |
| Auth exchange / OTP / refresh | Allow | Allow | Allow | Allow |
| Logout / Logout-all | `401` | Allow | Allow | Allow |
| Profile (`GET/PATCH/DELETE /users/me`) | `401` | Own only | Own only | Own only |
| Create draft report (`POST /reports`) | `401` | Allow | Allow | Allow |
| Own reports list (`GET /reports/mine`) | `401` | Own only | Own only | Own only |
| Read own report (`GET /reports/{id}`) | `401` | Owner only (`403` otherwise) | Owner only (use `MOD-02` for review) | Owner only (use `MOD-02` for review) |
| Edit/delete draft (`PATCH/DELETE /reports/{id}`) | `401` | Owner + `draft` only (`403`/`409`) | Owner + `draft` only | Owner + `draft` only |
| Withdraw pending (`POST /reports/{id}/withdraw`) | `401` | Owner + `pending` only (`403`/`409`) | Owner + `pending` only | Owner + `pending` only |
| Sign/confirm media & submit draft (`RPT-06`..`RPT-08`) | `401` | Owner + `draft` only (`403`/`409`) | Owner + `draft` only | Owner + `draft` only |
| Moderation (`/moderation/reports*`) | `401` | `403` | Allow | Allow |
| Admin (`/admin/collection-runs`, `/admin/data-quality`, `/admin/audit-logs`, `/admin/users/{id}/roles`) | `401` | `403` | `403` | Allow |
