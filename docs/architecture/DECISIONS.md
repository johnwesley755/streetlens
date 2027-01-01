# StreetLens — Architecture Decision Records (ADRs)

## Active Decisions (Phase 2.2 Authoritative)
- **ADR-005 (Active): Java 21 + Spring Boot 3.x Modular Monolith** — Selected for strong typing, Spring Security, JPA/Hibernate, Flyway, and `springdoc-openapi`.
- **ADR-006 (Active): Firebase Google Sign-In + Backend Email OTP -> Backend-Issued Application JWT** — Unifies both login methods under `Authorization: Bearer <ACCESS_TOKEN>` with PostgreSQL-backed `user_roles` and refresh token rotation.
- **ADR-007 (Active): Neon PostgreSQL + PostGIS (Subject to Verification)** — Serverless PostgreSQL with Flyway migrations; PostGIS compatibility `NEEDS VERIFICATION`.
- **ADR-008 (Active): Cloudinary Backend-Signed Direct Upload** — Optional report photos; API secret never in Flutter.

## Superseded / Rejected Historical Decisions
- **ADR-001 (Superseded):** Fastify/Node.js backend — *Superseded by ADR-005 (Java 21 + Spring Boot 3.x).*
- **ADR-002 (Superseded):** Supabase Auth — *Superseded by ADR-006 (Firebase Google Sign-In + Backend Email OTP + Spring Boot JWT).*
- **ADR-003 (Active):** Separate Lightweight Web Admin (`apps/admin`) for Moderation.
- **ADR-004 (Active):** `flutter_map` + OpenStreetMap Tiles for MVP.
