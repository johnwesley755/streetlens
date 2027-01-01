# StreetLens — Authentication & Authorization Specification (Phase 2.1)

## 1. Five Distinct Credentials
1. **Google OAuth Credentials:** Managed by Google/Firebase SDK on device; never sent to StreetLens API.
2. **Firebase ID Token:** Signed JWT from Firebase Auth proving Google Sign-In identity. Sent *once* to `POST /api/v1/auth/firebase-exchange`.
3. **Email OTP:** 6-digit `SecureRandom` code, 10-min TTL, max 5 attempts, 60s resend cooldown, stored as keyed **HMAC-SHA-256** (`OTP_HMAC_SECRET`) with constant-time verification in `email_otp_challenges`. Sent *only* to `POST /api/v1/auth/otp/verify`.
4. **Application Access JWT:** **RS256** (RSA 2048-bit) JWT issued by Spring Boot (`iss=streetlens-api`, `aud=streetlens-api`, `sub=user_profiles.id`, `jti`, 15m TTL). PostgreSQL `user_roles` is the sole authorization authority. Sent on all protected APIs via `Authorization: Bearer <ACCESS_TOKEN>`.
5. **Refresh Token:** 256-bit opaque random token, stored as SHA-256 hash in `refresh_tokens` with `family_id` for rotation and reuse detection (30d TTL).

## 2. Anti-Enumeration & Account Linking
- `POST /api/v1/auth/otp/request` always returns `202 Accepted` with a generic message regardless of whether the email exists.
- **No Silent Auto-Linking:** A Google Sign-In user and an Email OTP user are **never** automatically merged solely by matching email unless both identities are verified.

## 3. Refresh Token Rotation, Reuse Detection & Logout
- On `POST /api/v1/auth/refresh`, the presented token is hashed and looked up. If already `revoked_at IS NOT NULL`, **reuse is detected**: the entire `family_id` is immediately revoked (`401 Unauthorized`).
- **Single-Device Logout (`POST /api/v1/auth/logout`):** Revokes only the current refresh token family.
- **Revoke All Sessions (`POST /api/v1/auth/logout-all` or Account Deletion):** Revokes all `refresh_tokens` for `user_id`.

## 4. RBAC & IDOR/BOLA Prevention
- **PostgreSQL Authority:** PostgreSQL `user_roles` is the **sole source of truth** for roles (`user`, `moderator`, `admin`). Spring Security resolves roles from PostgreSQL on every request (with short-lived cache invalidated on role change), so role changes take effect immediately without waiting for JWT expiry.
- **Concurrent Refresh in Dio:** Flutter's `AuthInterceptor` uses a single-flight `Completer<void>` lock so simultaneous `401` responses trigger only **one** `POST /api/v1/auth/refresh` call; all queued requests retry with the new Access JWT.
- Every user-owned resource (`user_reports`, `report_media`) enforces `user_id = principal.id` unless caller has `moderator` or `admin` role.
