# StreetLens — Architecture Decision Records (ADRs)

## Active Decisions (Authoritative)
- **ADR-003 (Active):** Separate Lightweight Web Admin (`apps/admin`, React + Vite + TypeScript) for moderation and operations.
- **ADR-004 (Active):** `flutter_map` + OpenStreetMap Tiles for MVP (proper ODbL attribution required).
- **ADR-005 (Active):** Java 21 + Spring Boot 3.x Modular Monolith (`apps/backend`, Maven) — selected for strong typing, Spring Security, JPA/Hibernate, Flyway, and `springdoc-openapi`.
- **ADR-006 (Active):** Firebase Google Sign-In + Backend-Controlled Email OTP -> Backend-Issued **RS256** Application Access JWT (`iss=streetlens-api`, `aud=streetlens-api`, 15m TTL) + SHA-256-hashed opaque Refresh Token rotation, with PostgreSQL `user_roles` as sole RBAC authority.
- **ADR-007 (Active):** Neon PostgreSQL + PostGIS (`EPSG:4326`, Flyway-managed) — *PostGIS extension availability & tier limits `NEEDS VERIFICATION`.*
- **ADR-008 (Active):** Cloudinary Backend-Signed Direct Upload with independent server-side asset verification (optional report photos; secret never in Flutter).
- **ADR-009 (Active):** Draft-First Report Lifecycle (`draft` -> `pending` via explicit `/submit`; `draft` edit/delete; `pending` read-only with explicit `/withdraw` -> `withdrawn`).
- **ADR-010 (Active):** **Brevo Transactional REST API** (`POST https://api.brevo.com/v3/smtp/email`) replaces generic `SMTP_*` for Email OTP (bounded synchronous delivery; zero OTP at rest in DB) and opt-in non-OTP report lifecycle emails (`email_outbox` + `headers.idempotencyKey` 30-min TTL + atomic `email_daily_usage` quota ledger prioritizing OTP).
- **ADR-011 (Active):** **Firebase Cloud Messaging (FCM HTTP v1 via existing Firebase project/Admin SDK) + PostgreSQL In-App Notifications** (`V6` planned: 7 tables incl. per-device `notification_deliveries`, `notification_preferences` defaulting `false`/`false`, HMAC+AES-256-GCM token storage, `FOR UPDATE SKIP LOCKED` + lease/claim fencing tokens, at-least-once semantics, explicit soft-delete cleanup).
- **ADR-012 (Active — Candidate):** **OCI Always Free Ampere A1 (`ap-hyderabad-1`)** as preferred zero-recurring-cost backend hosting candidate (subject to account verification, capacity availability, and 7-day idle-reclamation risk; **Fly.io `sin`** noted as paid fallback only).

## Superseded / Rejected Historical Decisions
- **ADR-001 (Superseded):** Fastify/Node.js backend — *Superseded by ADR-005.*
- **ADR-002 (Superseded):** Supabase Auth — *Superseded by ADR-006.*
- **ADR-006-alt (Rejected):** ES256 JWT signing, BCrypt/plain SHA-256 OTP hashing, `streetlens-mobile`-only JWT audience, and JWT-claim-based RBAC — *Rejected in favor of RS256, HMAC-SHA-256 OTP, `streetlens-api` audience, and PostgreSQL `user_roles`.*
- **ADR-012-alt (Rejected):** Render free/paid hosting — *Rejected by product owner due to inactivity sleep on the free tier.* Generic `SMTP_*` configuration — *Superseded by ADR-010.* Legacy FCM server keys / Firestore notification storage — *Rejected by ADR-011.*
