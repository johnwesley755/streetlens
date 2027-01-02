# StreetLens — Security Architecture

**Status:** Authoritative (Phase 3 blocked pending product-owner approval)

1. **Zero Secrets in Clients:** Never embed Firebase service-account JSON, RSA private keys (`JWT_PRIVATE_KEY_BASE64`), `OTP_HMAC_SECRET`, Neon DB credentials, SMTP passwords, or `CLOUDINARY_API_SECRET` in `apps/mobile` or `apps/admin`.
2. **Authentication:**
   - **Google Sign-In:** Firebase Auth SDK -> Firebase ID token sent once to `POST /api/v1/auth/firebase-exchange` -> verified by Firebase Admin SDK -> Spring Boot issues **RS256** (RSA 2048-bit) Access JWT (`iss=streetlens-api`, `aud=streetlens-api`, `sub=user_profiles.id`, required `jti`, 15m TTL) + 256-bit opaque Refresh Token (SHA-256 hash stored, 30d TTL, rotated with reuse detection).
   - **Email OTP:** 6-digit `SecureRandom`, keyed **HMAC-SHA-256** (`OTP_HMAC_SECRET`), constant-time comparison, 10m TTL, max 5 attempts, 60s resend cooldown, single-use, anti-enumeration `202 Accepted`.
3. **Authorization & BOLA/IDOR Prevention:**
   - PostgreSQL `user_roles` is the **sole authorization authority**. JWT role claims must never be used for Spring Security authorization.
   - All protected endpoints require `Authorization: Bearer <ACCESS_TOKEN>`.
   - Return `401 Unauthorized` for missing/invalid/expired tokens, `403 Forbidden` for insufficient role/ownership, `409 Conflict` for invalid report state transitions.
   - Every user-owned resource (`user_reports`, `report_media`) enforces `user_id = principal.id` server-side. `GET /api/v1/reports/{id}` (`RPT-03`) is strictly owner-only — moderators and administrators must not bypass this owner-only endpoint. Moderator/admin read-only review occurs exclusively through `GET /api/v1/moderation/reports/{id}` (`MOD-02`), authorized server-side via PostgreSQL `user_roles`.
4. **Cloudinary Media Security:**
   - Backend-signed direct upload; `POST /api/v1/reports/{id}/media/sign` verifies ownership and `draft` status before signing.
   - On `POST /api/v1/reports/{id}/media`, Flutter sends **only** `cloudinaryPublicId`; Spring Boot independently fetches and verifies asset existence, folder/context ownership, resource type, MIME/format (`JPEG`/`PNG`/`WebP`), size (<= 5 MB), and count (<= 3) via Cloudinary server-side credentials.
5. **Input Validation, Rate Limiting & SQL Safety:**
   - Jakarta Bean Validation on all DTOs; max JSON body size 1 MB.
   - Parameterized queries only via Spring Data JPA / JDBC; zero string-concatenated SQL.
   - Rate limits: global 100 req/min/IP; OTP request/resend 3 req/10min/email + 60s cooldown; report creation 10 req/min/user.
6. **Transport, CORS & CSRF:**
   - HTTPS required in all non-local environments; Neon connections require `sslmode=require`.
   - Strict CORS allowlist for `apps/admin` origin only.
   - Stateless bearer-header API (no auth cookies); CSRF disabled on API routes while documented clearly.
7. **Logging, Privacy & Auditability:**
   - Never log JWTs, refresh tokens, OTPs, SMTP credentials, private keys, or Cloudinary secrets.
   - Immutable `audit_logs` records for all moderation actions, role changes, account deletions, and refresh-token reuse detections.
   - Account deletion soft-deletes/anonymizes `user_profiles`, revokes all refresh tokens, and deletes the Firebase Auth identity if present.
