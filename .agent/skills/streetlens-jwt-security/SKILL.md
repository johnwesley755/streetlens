---
name: streetlens-jwt-security
description: Enforce RS256 Application JWT, Email OTP HMAC-SHA-256, refresh token rotation/reuse detection, PostgreSQL RBAC, and BOLA/IDOR prevention.
---
# StreetLens JWT & Application Security Skill

## Activation Conditions
Load when working on Spring Security configuration, JWT issuance/validation, Email OTP, refresh tokens, RBAC annotations, or resource ownership checks.

## Purpose & Scope
Guarantee one unified, tamper-proof authentication and authorization boundary across `apps/backend`, `apps/mobile`, and `apps/admin`.

## Responsibilities
- Issue & validate **RS256 only** (RSA 2048-bit) Access JWTs.
- Implement backend Email OTP with keyed **HMAC-SHA-256** (`OTP_HMAC_SECRET`).
- Manage 256-bit opaque refresh tokens (SHA-256 hashed) with family rotation and reuse detection.
- Enforce PostgreSQL `user_roles` RBAC and server-side ownership checks.

## Required Files to Read
- `AGENTS.md`
- `docs/architecture/TECH_STACK_AND_AUTH_DECISIONS.md`
- `docs/architecture/AUTHENTICATION_AND_AUTHORIZATION.md`
- `docs/architecture/SECURITY_ARCHITECTURE.md`
- `docs/testing/SECURITY_TEST_MATRIX.md`

## Technology & Architecture Rules
- **JWT:** **RS256 only** (reject `HS256`, `ES256`, `none`). Claims: `iss=streetlens-api`, `aud=streetlens-api`, `sub=user_profiles.id`, required `jti`, `iat`, `exp` (900s / 15m TTL).
- **Email OTP:** 6-digit `SecureRandom`, keyed **HMAC-SHA-256** (`OTP_HMAC_SECRET`), `MessageDigest.isEqual` constant-time verify, 10m TTL, max 5 failed attempts, 60s resend cooldown, single-use, anti-enumeration `202 Accepted`.
- **Refresh Tokens:** 256-bit `SecureRandom` opaque string, SHA-256 hex stored in `refresh_tokens.token_hash`, `family_id` rotation, `SELECT ... FOR UPDATE` row lock, reuse revokes entire `family_id`.
- **RBAC:** PostgreSQL `user_roles` is the **sole authorization authority**. JWT role claims must NOT be used for Spring Security authorization.

## Workflow
1. Configure Spring Security stateless filter chain (`Authorization: Bearer <ACCESS_TOKEN>`).
2. Explicitly permit only public endpoints (`/health`, `/ready`, `/config`, `/auth/otp/*`, `/auth/firebase-exchange`, `/auth/refresh`, `/areas*`, `/streets*`, `/segments*`, `/map/geojson`).
3. Validate RS256 signature, `iss`, `aud`, `exp`, `iat`, `sub`, and `account_status == 'active'`.
4. Resolve authorities from PostgreSQL `user_roles` (short-lived cache invalidated on `ADM-04`).
5. Enforce ownership (`user_id == principal.id`) inside service methods for `user_reports` and `report_media`.
6. Write immutable `audit_logs` on role changes, moderation actions, account deletions, and token reuse.

## Security & Privacy Constraints
- `401 Unauthorized` for missing/invalid/expired/wrong-aud/non-RS256 tokens.
- `403 Forbidden` for authenticated principals lacking role or ownership.
- `409 Conflict` for invalid report state transitions.
- Never return detailed JWT verification internals to clients.

## Failure & Edge Cases
- Concurrent refresh requests: Flutter single-flight lock + server `SELECT ... FOR UPDATE` prevent false-positive reuse revocations.
- OTP brute-force (> 5 attempts) locks the challenge; new request respects 60s cooldown.
- User sending `"role": "admin"` in `PATCH /users/me` must be rejected or ignored.

## Testing & Validation Requirements
- Cover `SEC-01`..`SEC-20` from `docs/testing/SECURITY_TEST_MATRIX.md` in Spring Security MockMvc/integration tests.

## Completion Checklist
- [ ] RS256 only; `ES256`/`HS256`/`none` rejected with `401`.
- [ ] `iss` and `aud` both strictly equal `streetlens-api`.
- [ ] OTP uses keyed `HMAC-SHA-256` + constant-time verify.
- [ ] Roles resolved solely from PostgreSQL `user_roles`.
- [ ] Refresh token reuse revokes entire `family_id`.

## Related Skills
`streetlens-firebase-auth`, `streetlens-security-privacy`, `streetlens-springboot-backend`, `streetlens-testing`.

## Prohibited Actions
- Never authorize from JWT role claims or client-supplied `userId`/`role`.
- Never log raw JWTs, refresh tokens, or OTPs.
- Never use plain SHA-256 or BCrypt for OTP hashing in contradiction of the HMAC-SHA-256 decision.
