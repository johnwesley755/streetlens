# StreetLens — Tech Stack & Authentication Decisions

**Date:** 2027-01-01  
**Status:** Authoritative Architecture Baseline (Phase 3 blocked pending product-owner approval)

---

## 1. Mandatory Stack Decisions

| Area | Selected Approach | Rejected / Superseded Alternatives | Rationale & Trade-offs | Verification Status |
|---|---|---|---|---|
| **Mobile** | Flutter + Dart + Material 3 + Riverpod + GoRouter + Dio + `flutter_map` + `flutter_secure_storage` | React Native, Native Kotlin | Native performance, Android-first and iOS-ready, zero per-load map billing with OSM tiles. | Verified design |
| **Backend** | Java 21 LTS + Spring Boot 3.x (Modular Monolith) + Maven | Node.js/Fastify, Express, Microservices *(superseded)* | Strong typing, Spring Security, JPA/Flyway maturity; modular monolith avoids distributed complexity. | Verified design |
| **Database** | Neon PostgreSQL + PostGIS (`EPSG:4326`) + Flyway | Self-hosted Postgres, Supabase *(superseded)* | Serverless PostgreSQL with SSL and branching. PostGIS extension availability & tier limits require verification before provisioning. | `NEEDS VERIFICATION` |
| **Web Admin** | React + Vite + TypeScript (static SPA) | Admin screens inside mobile app | Cleaner mobile UX, smaller APK, efficient queue/review workflows. Node.js/npm used solely for frontend tooling. | Verified design |
| **Media** | Cloudinary (backend-signed direct upload + server-side verification) | S3 + CloudFront, Backend-proxied upload | Automatic optimization and zero binary proxy load on Spring Boot. | `NEEDS VERIFICATION` (free-tier limits) |
| **Data Pipeline** | Python 3.11+ (`osmnx`, `geopandas`, `shapely`, `httpx`, `pandas`, `psycopg`) | Java GeoTools | Mature geospatial ecosystem for OSM/Overpass and Shapely validation. | Verified design |
| **Email Delivery** | **Brevo Transactional REST API** (`POST https://api.brevo.com/v3/smtp/email`, `api-key` header) | Generic SMTP, SMS OTP | 300 emails/day free quota (no card), `headers.idempotencyKey` (30-min TTL), sender/domain authentication (DKIM/DMARC), webhooks. | Verified (`2027-01-02`); domain purchase pending |
| **Push & In-App Notifications** | Existing **Firebase project + FCM HTTP v1 (Admin SDK)** for delivery + **PostgreSQL** for persistent history & outboxes | Firestore/Realtime DB, Redis, RabbitMQ, legacy FCM keys | Reuses existing Firebase project; no extra queue cost; PostgreSQL remains source of truth. | Verified (`2027-01-02`) |
| **Backend Hosting Candidate** | **OCI Always Free Ampere A1** (`ap-hyderabad-1` preferred candidate, ARM64 + Caddy) | Render *(rejected: inactivity sleep)*, Koyeb Free *(1h sleep)* | Only verified `$0/mo` always-on Java 21 candidate; card verification, capacity & 7-day idle reclamation apply. | `NEEDS VERIFICATION` (account/capacity) |

---

## 2. Authentication Architecture Decision: Option B (Backend-Issued Application JWT)

### Five Distinct Credentials
1. **Google OAuth Access Token:** Short-lived Google credential used only by the Firebase SDK on device. Never sent to the StreetLens API.
2. **Firebase ID Token:** Signed JWT proving Firebase identity (Google Sign-In). Sent *once* to `POST /api/v1/auth/firebase-exchange`. Never used as the normal API bearer token.
3. **Email OTP Verification Code:** 6-digit one-time code for email registration and subsequent login. Sent *only* to `POST /api/v1/auth/otp/verify`.
4. **Application Access JWT:** Short-lived (15-minute) **RS256** JWT issued by Spring Boot. Sent on all protected API calls via `Authorization: Bearer <ACCESS_TOKEN>`.
5. **Refresh Token:** Opaque 256-bit cryptographically secure random token, stored as a **SHA-256 hash** in PostgreSQL `refresh_tokens`, rotated on use with reuse detection.

### Why Option B over Option A (Direct Firebase ID Token)
- **Unified Contract:** Both Google Sign-In and backend Email OTP produce the exact same Spring Boot Access JWT + Refresh Token pair.
- **Email Collision Rule:** `user_profiles.email` is `UNIQUE`. If Google Sign-In returns an email already registered via Email OTP (`firebase_uid IS NULL`), the backend returns **`409 Conflict` (`ACCOUNT_EMAIL_CONFLICT`)** without silently merging accounts (explicit linking is Post-MVP).
- **Immediate Revocation:** Refresh tokens are revoked in PostgreSQL on logout, logout-all, suspension, or account deletion.
- **Server-Side RBAC:** Authorization roles (`user`, `moderator`, `admin`) are stored and resolved solely from PostgreSQL `user_roles`, never from client-editable claims.

---

## 3. Final JWT Contract
- **Signing Algorithm:** **RS256 only** (RSA 2048-bit or stronger asymmetric key pair).
- **Issuer (`iss`):** `streetlens-api`
- **Audience (`aud`):** `streetlens-api` (shared API resource audience for both mobile and web admin clients)
- **Subject (`sub`):** `user_profiles.id` (application UUID, never `firebase_uid`)
- **Required Claims:** `iss`, `aud`, `sub`, `jti` (unique UUID), `iat`, `exp`
- **Access Token TTL:** `900` seconds (15 minutes)
- **Key Management:** Private key loaded from `JWT_PRIVATE_KEY_BASE64` (backend only); public key loaded from `JWT_PUBLIC_KEY_BASE64`. Zero signing keys in Flutter or Web Admin.
- **Authorization Authority:** PostgreSQL `user_roles` is the sole authorization authority. JWT role claims must not be used for Spring Security authorization.

---

## 4. Email OTP Registration & Login Strategy
- **Selected Channel:** **Backend-Controlled Email OTP** via **Brevo Transactional REST API** (`POST https://api.brevo.com/v3/smtp/email`, backend `api-key` header — replaces generic `SMTP_*` configuration; avoids per-SMS costs and India DLT registration delays).
- **Delivery Design:** Bounded synchronous/non-leaking Brevo REST delivery (3s connect / 5s read timeout) so **raw OTPs never touch the database** (no plaintext or encrypted OTP outbox). Global daily quota ledger (`email_daily_usage`) tracks **all** sends (OTP + lifecycle) and reserves daily headroom for mandatory OTP/security emails within Brevo's 300/day free quota.
- **Security Rules:**
  - 6-digit code generated via `java.security.SecureRandom`.
  - Stored as keyed **HMAC-SHA-256** using server-side `OTP_HMAC_SECRET` in `email_otp_challenges.otp_hash`.
  - Constant-time comparison (`MessageDigest.isEqual`) on verification.
  - 10-minute TTL (`expires_at`).
  - Maximum 5 failed verification attempts per challenge.
  - 60-second resend cooldown per email.
  - Single-use (`consumed_at` set atomically on success).
  - Anti-enumeration: `POST /api/v1/auth/otp/request` and `/resend` always return `202 Accepted`.
  - Mandatory security email: never disabled by `notification_preferences`.

---

## 5. Superseded Decisions Note
- Earlier proposals for Fastify/Node.js backend, Supabase Auth, ES256 signing, BCrypt/plain SHA-256 OTP hashing, and `streetlens-mobile`-only JWT audience are **superseded** and recorded strictly for historical traceability in `docs/architecture/DECISIONS.md` and old phase reports.
