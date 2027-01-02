# StreetLens — Environment Setup (Windows)

1. **Prerequisites:**
   - Java 21 LTS & Maven Wrapper (`.\mvnw.cmd`) for `apps/backend`
   - Flutter SDK 3.x & Android toolchain (`flutter doctor`) for `apps/mobile`
   - Python 3.11+ for `data-pipeline/`
   - Node.js 22 LTS & npm **only** for `apps/admin` (React + Vite + TypeScript)
2. **Environment Variables:** Copy `.env.example` to `.env` and configure:
   - **Neon PostgreSQL:** `DATABASE_URL` (`sslmode=require`), `DATABASE_USERNAME`, `DATABASE_PASSWORD`
   - **Firebase Admin SDK (Backend Only — Auth & FCM HTTP v1):** `FIREBASE_PROJECT_ID`, `FIREBASE_SERVICE_ACCOUNT_JSON_BASE64`
   - **Cloudinary (Backend Only):** `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`
   - **Spring Boot JWT & Email OTP:** `JWT_PRIVATE_KEY_BASE64`, `JWT_PUBLIC_KEY_BASE64`, `OTP_HMAC_SECRET`
   - **Brevo Transactional Email API (Backend Only — replaces generic `SMTP_*`):** `BREVO_API_KEY`, `BREVO_SENDER_EMAIL`, `BREVO_SENDER_NAME`, `BREVO_OTP_TEMPLATE_ID`, `BREVO_REPORT_STATUS_TEMPLATE_ID`, `BREVO_DAILY_LIMIT`, `BREVO_OTP_RESERVED_DAILY`, `BREVO_QUOTA_TIMEZONE` (**required explicit IANA timezone** matching Brevo `Settings > General`; fail-fast validated at startup with no implicit UTC default)
   - **Notifications & Device Token Security (Backend Only):** `OUTBOX_ENABLED` (`false` until Phase 3 worker enabled), `DEVICE_TOKEN_HMAC_KEY_VERSION`, `DEVICE_TOKEN_HMAC_KEY`, `DEVICE_TOKEN_HMAC_KEY_PREVIOUS` / `DEVICE_TOKEN_HMAC_KEY_PREVIOUS_VERSION`, `DEVICE_TOKEN_ENCRYPTION_KEY_VERSION`, `DEVICE_TOKEN_ENCRYPTION_KEY`, `DEVICE_TOKEN_ENCRYPTION_KEY_PREVIOUS` / `DEVICE_TOKEN_ENCRYPTION_KEY_PREVIOUS_VERSION`
