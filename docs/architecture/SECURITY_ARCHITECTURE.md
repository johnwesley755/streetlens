# StreetLens — Security Architecture (Phase 2)

1. **Zero Secrets in Flutter:** No Firebase service-account JSON, JWT signing keys, Neon DB URLs, or Cloudinary API secrets in `apps/mobile`.
2. **Authentication:**
   - Google Sign-In -> Firebase ID token -> `POST /api/v1/auth/firebase-exchange` -> verified by Firebase Admin SDK -> Spring Boot issues **RS256** Access JWT (`aud=streetlens-api`, 15m) + hashed Refresh Token (30d).
   - Email OTP -> 6-digit `SecureRandom`, hashed in `email_otp_challenges`, 10m TTL, max 5 attempts, 60s resend cooldown.
3. **Authorization:** Spring Security validates Access JWT on every protected endpoint; resolves `roles` from PostgreSQL `user_roles`; enforces `user_id = principal.id` for BOLA/IDOR prevention.
4. **Cloudinary:** Backend-signed direct upload; `POST /api/v1/reports/:id/media/sign` verifies report ownership before signing.
5. **Auditability:** All moderation actions, role changes, and account deletions write to `audit_logs`.
