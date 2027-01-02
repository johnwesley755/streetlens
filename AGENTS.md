# StreetLens — Master AI Agent Instructions (`AGENTS.md`)

**Status:** Local `apps/backend` P3-1 scaffold and Flyway `V1`..`V6` SQL migration files already exist in the repository (commit `a9839c8`, **awaiting JDK 21 runtime/Failsafe verification and P3-1 audit review**). **P3-2 and all subsequent feature implementation (`auth`, business modules, `apps/mobile`, `apps/admin`, `data-pipeline`), live database objects, cloud provisioning, and deployments remain BLOCKED pending separate explicit product-owner approval.**  
**Rule:** Every AI agent MUST read this file before modifying any documentation or code.

---

## 1. Phase 3 Approval Gate (Mandatory)
- **Existing Repository State (Unverified at Runtime):** `apps/backend` (Java 21 + Spring Boot 3.4.3 scaffold + Flyway `V1`..`V6` SQL files) already exists in commit `a9839c8`; do **not** delete it, and do **not** claim runtime/integration tests passed until executed with JDK 21 and Maven (`.\mvnw.cmd verify`).
- **Blocked Pending Separate Explicit Product-Owner Approval:** Do NOT implement P3-2+ (`auth`, `users`, business APIs, outbox workers), do NOT create `apps/mobile`, `apps/admin`, `data-pipeline`, live database objects, real credentials, cloud resources, or deployments.

---

## 2. Product Context
StreetLens is a mobile-first street intelligence and pedestrian exploration application for OMR (Old Mahabalipuram Road), Chennai, Tamil Nadu, India:
1. Perungudi
2. Kandhanchavadi
3. Thoraipakkam
4. Sholinganallur
5. Navalur

- **Non-Negotiable Rules:**
  - Guest browsing (map, area selection, search, street details) must work without login or GPS.
  - Never infer pedestrian crowding from vehicle traffic.
  - Never treat missing OSM tags as `absent` (use `unknown` or `not_mapped`).
  - Never promise guaranteed wheelchair accessibility from incomplete tags.
  - Keep **evidence status** (`present`, `absent`, `unknown`, `not_mapped`, `conflicting`) strictly separate from **freshness** (`current`, `aging`, `stale`, `unknown`).

---

## 3. Mandatory Technology Stack
- **Mobile (`apps/mobile`):** Flutter, Dart, Material 3, Riverpod, GoRouter, Dio, `flutter_secure_storage`, `flutter_map`, Firebase Auth SDK (Google Sign-In). Android first, iOS-compatible.
- **Backend (`apps/backend`):** Java 21 LTS, Spring Boot 3.x (Modular Monolith), Spring Security, Maven Wrapper (`.\mvnw.cmd`), Spring Data JPA, Hibernate, Flyway, Jakarta Bean Validation, `springdoc-openapi`, Firebase Admin SDK.
- **Database:** Neon PostgreSQL + PostGIS (`EPSG:4326`), managed via Flyway migrations (`spring.jpa.hibernate.ddl-auto=validate`; **PostgreSQL is also the sole source of truth for persistent in-app notification history, preferences, device registrations, outboxes, and daily email quota** — planned `V6`).
- **Web Admin (`apps/admin`):** React, Vite, TypeScript static SPA (Cloudflare Pages). Node.js/npm is allowed **only** for React frontend tooling.
- **Media Storage:** Cloudinary (optional report photos; backend-signed direct upload; independent server-side verification; zero secrets in Flutter).
- **Email & Push:** **Brevo Transactional REST API** (`POST https://api.brevo.com/v3/smtp/email`, backend `api-key` header) replaces generic `SMTP_*` for Email OTP (bounded sync; zero OTP at rest) and opt-in lifecycle emails. Existing **Firebase project + FCM HTTP v1 / Admin SDK** delivers optional push notifications (no Firestore/legacy server keys).
- **Backend Hosting Candidate:** **OCI Always Free Ampere A1** (`ap-hyderabad-1` preferred candidate, ARM64 + Caddy; capacity/reclamation/card-verification apply; **Render is rejected**).
- **Data Pipeline (`data-pipeline/`):** Python 3.11+ (`osmnx`, `geopandas`, `shapely`, `httpx`, `pandas`, `psycopg`). Independent of Spring Boot API.
- **Prohibited:** Express, Fastify, Node.js backend, Render hosting, Supabase Auth, Supabase JWT, Firebase database/Firestore, Redis/RabbitMQ/paid queues, direct database access from Flutter, microservices for MVP.

---

## 4. Canonical Authentication & Authorization Contract
- **Google Sign-In:** Flutter Firebase Auth -> Firebase ID token sent *once* to `POST /api/v1/auth/firebase-exchange` -> Spring Boot verifies via Firebase Admin SDK -> issues StreetLens Access JWT + opaque Refresh Token.
- **Email OTP:** Backend-controlled 6-digit `SecureRandom` code, keyed **HMAC-SHA-256** (`OTP_HMAC_SECRET`), constant-time verification, 10-minute TTL, max 5 attempts, 60-second resend cooldown, single-use, anti-enumeration `202 Accepted`.
- **Application Access JWT:** **RS256 only** (RSA 2048-bit), `iss=streetlens-api`, `aud=streetlens-api`, `sub=user_profiles.id`, required `jti`, 15-minute TTL.
- **Refresh Tokens:** 256-bit cryptographically secure opaque random token, stored as SHA-256 hash in PostgreSQL `refresh_tokens`, rotated on use, reuse detection revoking entire `family_id`.
- **Header Contract:** All protected backend endpoints require `Authorization: Bearer <ACCESS_TOKEN>`. Flutter Dio `AuthInterceptor` attaches this automatically with single-flight refresh; screens never construct auth headers.
- **Status Codes:** `401 Unauthorized` = missing/invalid/expired token. `403 Forbidden` = authenticated principal lacks role/ownership. `409 Conflict` = invalid state transition or concurrency conflict.
- **RBAC Authority:** PostgreSQL `user_roles` is the **sole authorization authority**. Roles (`user`, `moderator`, `admin`) must NEVER be trusted from JWT claims or client-supplied payloads.

---

## 5. Authoritative Sources of Truth
- **Product:** `docs/product/PRD.md`, `docs/product/MVP_SCOPE.md`
- **API Contract:** `docs/api/openapi.yaml` (canonical), `docs/api/API_SPECIFICATION.md`, `docs/api/ADMIN_API_SPECIFICATION.md`
- **Database:** `docs/architecture/database-schema-reference.yaml` (canonical), `docs/architecture/DATABASE_DESIGN.md`
- **Auth & Security:** `docs/architecture/AUTHENTICATION_AND_AUTHORIZATION.md`, `docs/architecture/SECURITY_ARCHITECTURE.md`, `docs/architecture/TECH_STACK_AND_AUTH_DECISIONS.md`
- **UX:** `docs/ux/MOBILE_SCREEN_SPECIFICATIONS.md`, `docs/ux/WEB_ADMIN_SCREEN_SPECIFICATIONS.md`, `docs/ux/NAVIGATION_AND_FLOWS.md`
- **Data:** `docs/data/DATA_COLLECTION_SPECIFICATION.md`, `docs/data/DATA_QUALITY_RULES.md`, `docs/data/DATA_SOURCE_REGISTER.md`

When two documents conflict, resolve the conflict against these authoritative sources and update the validator so it cannot regress.

---

## 6. Secret Management & Security
- **Zero secrets in Flutter:** Never embed Firebase service-account JSON, RSA JWT private keys, `OTP_HMAC_SECRET`, `BREVO_API_KEY`, `DEVICE_TOKEN_HMAC_KEY`, `DEVICE_TOKEN_ENCRYPTION_KEY`, Neon DB credentials, or `CLOUDINARY_API_SECRET` in `apps/mobile` or `apps/admin`.
- **Ownership:** Every user-owned resource enforces `user_id = principal.id` server-side.
- **Logging:** Never log JWTs, refresh tokens, OTPs, `BREVO_API_KEY`, encryption keys, FCM registration tokens, or private keys.

---

## 7. Agent Skill Discovery (`.agent/skills/`)
`.agent/skills/` is the **sole authoritative** executable skill directory (do NOT recreate skills in `docs/agent-skills/`). Load all relevant skills before starting a task (see `docs/architecture/AGENT_SKILL_INDEX.md`):
- `.agent/skills/streetlens-core/SKILL.md`
- `.agent/skills/streetlens-springboot-backend/SKILL.md`
- `.agent/skills/streetlens-flutter-mobile/SKILL.md`
- `.agent/skills/streetlens-firebase-auth/SKILL.md`
- `.agent/skills/streetlens-jwt-security/SKILL.md`
- `.agent/skills/streetlens-neon-postgres/SKILL.md`
- `.agent/skills/streetlens-cloudinary/SKILL.md`
- `.agent/skills/streetlens-api-contract/SKILL.md`
- `.agent/skills/streetlens-geospatial-data/SKILL.md`
- `.agent/skills/streetlens-security-privacy/SKILL.md`
- `.agent/skills/streetlens-testing/SKILL.md`
- `.agent/skills/streetlens-admin-web/SKILL.md`
- `.agent/skills/streetlens-documentation-orchestrator/SKILL.md`

---

## 8. Validation & Completion Rules
- **Documentation validation (current phase):** Requires Python 3.11+ (repo baseline; `validate_docs.py` uses Python 3.9+ syntax) with `PyYAML>=6.0.2` and `shapely>=2.0.6` (`tools/documentation-validation/requirements.txt`; geometry test uses instance `.intersection()` methods, tested on `shapely 2.0.6` and `2.1.2` with Python `3.13.5`). Run:
  - `python -m pip install -r tools/documentation-validation/requirements.txt`
  - `python tools/documentation-validation/validate_docs.py`
  - `python -m unittest discover -s tools/documentation-validation -v`
- **Future application milestones (only after Phase 3 approval):** Never mark a milestone complete without running automated tests (`.\mvnw.cmd test`, `flutter test`, `npm test` for `apps/admin`, `pytest -v` for `data-pipeline`) and reporting actual observed results.
