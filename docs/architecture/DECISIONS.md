# StreetLens — Architecture Decision Records (ADRs)

## Active Decisions (Authoritative)
- **ADR-003 (Active):** Separate Lightweight Web Admin (`apps/admin`, React + Vite + TypeScript) for moderation and operations.
- **ADR-004 (Active):** `flutter_map` + OpenStreetMap Tiles for MVP (proper ODbL attribution required).
- **ADR-005 (Active):** Java 21 + Spring Boot 3.x Modular Monolith (`apps/backend`, Maven) — selected for strong typing, Spring Security, JPA/Hibernate, Flyway, and `springdoc-openapi`.
- **ADR-006 (Active):** Firebase Google Sign-In + Backend-Controlled Email OTP -> Backend-Issued **RS256** Application Access JWT (`iss=streetlens-api`, `aud=streetlens-api`, 15m TTL) + SHA-256-hashed opaque Refresh Token rotation, with PostgreSQL `user_roles` as sole RBAC authority.
- **ADR-007 (Active):** Neon PostgreSQL + PostGIS (`EPSG:4326`, Flyway-managed) — *PostGIS extension availability & tier limits `NEEDS VERIFICATION`.*
- **ADR-008 (Active):** Cloudinary Backend-Signed Direct Upload with independent server-side asset verification (optional report photos; secret never in Flutter).
- **ADR-009 (Active):** Draft-First Report Lifecycle (`draft` -> `pending` via explicit `/submit`; `draft` edit/delete; `pending` read-only with explicit `/withdraw` -> `withdrawn`).

## Superseded / Rejected Historical Decisions
- **ADR-001 (Superseded):** Fastify/Node.js backend — *Superseded by ADR-005.*
- **ADR-002 (Superseded):** Supabase Auth — *Superseded by ADR-006.*
- **ADR-006-alt (Rejected):** ES256 JWT signing, BCrypt/plain SHA-256 OTP hashing, `streetlens-mobile`-only JWT audience, and JWT-claim-based RBAC — *Rejected in favor of RS256, HMAC-SHA-256 OTP, `streetlens-api` audience, and PostgreSQL `user_roles`.*
