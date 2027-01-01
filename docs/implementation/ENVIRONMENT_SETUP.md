# StreetLens — Environment Setup (Windows)

1. **Prerequisites:**
   - Java 21 LTS & Maven Wrapper (`.\mvnw.cmd`) for `apps/backend`
   - Flutter SDK 3.x & Android toolchain (`flutter doctor`) for `apps/mobile`
   - Python 3.11+ for `data-pipeline/`
   - Node.js 22 LTS & npm **only** for `apps/admin` (React + Vite + TypeScript)
2. **Environment Variables:** Copy `.env.example` to `.env` and configure:
   - **Neon PostgreSQL:** `DATABASE_URL` (`sslmode=require`), `DATABASE_USERNAME`, `DATABASE_PASSWORD`
   - **Firebase Admin SDK (Backend Only):** `FIREBASE_PROJECT_ID`, `FIREBASE_SERVICE_ACCOUNT_JSON_BASE64`
   - **Cloudinary (Backend Only):** `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`
   - **Spring Boot JWT & Email OTP:** `JWT_PRIVATE_KEY_BASE64`, `JWT_PUBLIC_KEY_BASE64`, `OTP_HMAC_SECRET`, `SMTP_*`
