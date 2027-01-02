---
name: streetlens-security-privacy
description: Enforce cross-system secret management, PII minimization, secure logging, retention, and account deletion across StreetLens.
---
# StreetLens Security & Privacy Skill

## Activation Conditions
Load alongside any skill handling authentication, secrets, user profiles, location data, Cloudinary uploads, moderation, audit logs, or deployment.

## Purpose & Scope
Ensure privacy-by-design, least privilege, and zero secret exposure across Mobile, Backend, Web Admin, Database, and Data Pipeline.

## Responsibilities
- Enforce zero secrets in client bundles (`apps/mobile`, `apps/admin`) and Git.
- Enforce PII minimization (moderators see `reporterDisplayName`, never email/Firebase UID/raw tokens).
- Define safe logging, retention, and GDPR-aligned account deletion/anonymisation rules.

## Required Files to Read
- `AGENTS.md`
- `docs/architecture/SECURITY_ARCHITECTURE.md`
- `docs/architecture/AUTHENTICATION_AND_AUTHORIZATION.md`
- `docs/architecture/DATABASE_DESIGN.md`
- `.env.example`

## Technology & Architecture Rules
- All non-local traffic uses HTTPS; Neon connections require `sslmode=require`.
- Strict CORS allowlist for `apps/admin` origin only.
- Rate limits: global 100 req/min/IP; OTP 3 req/10min/email + 60s cooldown; report creation 10 req/min/user.
- Community reports operate under a user-granted non-exclusive platform display/moderation license (not CC-BY).

## Workflow
1. Verify no credentials, private keys, or live tokens appear in code, docs, or `.env.example`.
2. Check every new endpoint enforces `401` / `403` and ownership checks.
3. Verify logs redact `Authorization`, `refreshToken`, `otp`, `idToken`, `BREVO_API_KEY`, `DEVICE_TOKEN_HMAC_KEY`, `DEVICE_TOKEN_HMAC_KEY_PREVIOUS`, `DEVICE_TOKEN_ENCRYPTION_KEY`, `DEVICE_TOKEN_ENCRYPTION_KEY_PREVIOUS`, raw FCM tokens, and Cloudinary secrets.
4. Confirm logout (`AUTH-06`/`AUTH-07`) and soft-delete (`DELETE /api/v1/users/me`) explicitly revoke devices and clear **both** `fcm_token_hash` and `fcm_token_encrypted`; soft-delete also resets preferences to `false`/`false`, purges `notifications`, scrubs `email_outbox.payload_json`, cancels pending jobs (`skipped`), writes `audit_logs`, and deletes Firebase identity **after commit**. Distinguish the 5 logout delivery-race states (pending, claimed-but-unsent, already-in-flight external request, FCM-accepted message, future attempts) — never claim a DB transaction can recall accepted FCM messages or guarantee zero in-flight pushes. Rotate `hmac_key_version` and `encryption_key_version` independently and retire old keys only when zero active rows reference them.
5. Keep Brevo EU processing (OVH France/Germany; backups GCP Belgium), Neon Singapore hosting, FCM minimal payloads, DPDP Rules 2025 (`13 May 2027` core commencement), and CERT-In 2022 log residency flagged as `NEEDS QUALIFIED LEGAL REVIEW`.

## Security & Privacy Constraints
- Never store plain-text OTPs or refresh tokens (HMAC-SHA-256 for OTP, SHA-256 for refresh tokens).
- Never trust client-provided roles, user IDs, or Cloudinary metadata.
- Never force GPS permission for guest exploration.

## Failure & Edge Cases
- Accidental secret commit -> treat as compromised, rotate immediately, purge history if appropriate.
- Audit log failure on moderation/role mutation -> roll back transaction so no unaudited privileged change persists.

## Testing & Validation Requirements
- Verify all `SEC-01`..`SEC-22` cases in `docs/testing/SECURITY_TEST_MATRIX.md` after Phase 3 approval.

## Completion Checklist
- [ ] Zero secrets in `.env.example`, docs, or client apps.
- [ ] PII minimized in `ModerationReportResponse` and public responses.
- [ ] Secure logging redaction rules followed.
- [ ] Account deletion and retention policies respected.

## Related Skills
`streetlens-jwt-security`, `streetlens-firebase-auth`, `streetlens-cloudinary`, `streetlens-neon-postgres`.

## Prohibited Actions
- Never commit real API keys, service-account JSON, or RSA private keys.
- Never log JWTs, OTPs, or passwords.
