# StreetLens — Tech Stack & Authentication Decisions

**Date:** 2027-01-01  
**Status:** Phase 1 Architecture Baseline

---

## 1. Mandatory Stack Decisions

| Area | Selected Approach | Alternatives Considered | Rationale & Trade-offs | Verification Status |
|---|---|---|---|---|
| **Mobile** | Flutter + Dart + Material 3 + Riverpod + GoRouter + Dio + `flutter_map` | React Native, Native Kotlin | Native performance, single codebase (Android MVP, iOS-ready), zero map-load billing with OSM tiles. | Verified |
| **Backend** | Java 21 LTS + Spring Boot 3.x (Modular Monolith) + Maven | Node.js/Fastify, Microservices | Strong typing, Spring Security, JPA/Flyway maturity; modular monolith avoids distributed complexity. | Verified |
| **Database** | Neon PostgreSQL + PostGIS + Flyway | Self-hosted Postgres, Supabase | Serverless Postgres with branching & SSL; PostGIS extension support `NEEDS VERIFICATION` on selected Neon tier. | `NEEDS VERIFICATION` |
| **Media** | Cloudinary (Backend-signed direct upload) | S3 + CloudFront, Backend-proxied upload | Automatic image optimization, zero binary proxying load on Spring Boot. | Verified |
| **Data Pipeline** | Python (`osmnx`, `geopandas`, `shapely`, `httpx`) | Java GeoTools | Superior geospatial ecosystem for OSM/Overpass and Shapely validation. | Verified |

---

## 2. Authentication Architecture Decision: Option B (Backend-Issued Application JWT)

### Token Distinction
1. **Google OAuth Access Token:** Short-lived Google credential used only by Firebase SDK to sign into Firebase. Never sent to StreetLens API.
2. **Firebase ID Token:** Signed JWT proving Firebase identity (Google Sign-In). Sent *once* to `POST /api/v1/auth/firebase-exchange`.
3. **OTP Verification Code:** 6-digit one-time code for email registration. Sent *only* to `POST /api/v1/auth/otp/verify`.
4. **Application Access JWT:** Short-lived (15 min) RS256/ES256 JWT issued by Spring Boot. Sent on all protected API calls via `Authorization: Bearer <ACCESS_TOKEN>`.
5. **Refresh Token:** Opaque 256-bit random token, stored **hashed (SHA-256)** in PostgreSQL with rotation and reuse detection.

### Why Option B over Option A (Direct Firebase ID Token)
- **Unified Contract:** Both Google Sign-In and Email+OTP registration produce the exact same Spring Boot Access JWT + Refresh Token pair.
- **Immediate Revocation:** Refresh tokens can be revoked in PostgreSQL on logout, password reset, or account deletion.
- **RBAC Control:** Spring Boot embeds `user_id` and resolves `roles` (`user`, `moderator`, `admin`) from PostgreSQL `user_roles`.

---

## 3. OTP Registration & Login Strategy
- **Selected Channel:** **Backend-Controlled Email OTP** via transactional SMTP provider (avoids SMS per-message costs and DLT registration delays in India).
- **Security Rules:** 6-digit `SecureRandom`, stored as keyed **HMAC-SHA-256** (`OTP_HMAC_SECRET`) with constant-time verification, 10-minute TTL, max 5 attempts, 60-second resend cooldown, single-use.
- **JWT Signing Algorithm:** **RS256** (RSA 2048-bit) with `iss=streetlens-api`, `aud=streetlens-api` (shared API resource audience for both mobile and web admin), `sub=user_profiles.id`, `jti`, 15-minute TTL. PostgreSQL `user_roles` is the sole authorization authority.
