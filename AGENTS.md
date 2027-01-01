# StreetLens — Master AI Agent Instructions (`AGENTS.md`)

**Phase:** Phase 2.3 complete — awaiting product-owner approval.  
**Rule:** Every coding agent MUST read this file before making any source-code changes.

---

## 1. Product Context
StreetLens is a mobile-first street intelligence and pedestrian exploration application for OMR (Old Mahabalipuram Road), Chennai, Tamil Nadu, India:
1. Perungudi
2. Kandhanchavadi
3. Thoraipakkam
4. Sholinganallur
5. Navalur

- **Non-Negotiable Rules:**
  - Guest browsing (map, search, street details) must work without login or GPS.
  - Never infer pedestrian crowding from vehicle traffic.
  - Never treat missing OSM tags as `absent` (use `unknown` or `not_mapped`).
  - Never promise guaranteed wheelchair accessibility from incomplete tags.

## 2. Mandatory Technology Stack
- **Mobile (`apps/mobile`):** Flutter, Dart, Material 3, Riverpod, GoRouter, Dio, `flutter_secure_storage`, `flutter_map`, Firebase Auth SDK (Google Sign-In). Android first, iOS-compatible.
- **Backend (`apps/backend`):** Java 21 LTS, Spring Boot 3.x (Modular Monolith), Spring Security, Maven, Spring Data JPA, Hibernate, Flyway, Bean Validation, `springdoc-openapi`.
- **Database:** Neon PostgreSQL + PostGIS (`EPSG:4326`), managed via Flyway migrations.
- **Auth & Tokens:** Firebase Auth (Google Sign-In) + Backend-controlled Email OTP registration -> **Backend-issued Application Access JWT + Refresh Token**.
- **Media Storage:** Cloudinary (optional report photos; backend-signed upload; no secrets in Flutter).
- **Data Pipeline (`data-pipeline/`):** Python 3.11+ (`osmnx`, `geopandas`, `shapely`, `httpx`, `pandas`). Independent of Spring Boot API.

## 3. Authentication & Header Contract
- All protected backend endpoints require: `Authorization: Bearer <ACCESS_TOKEN>`
- Dio interceptor attaches this header automatically; screens never construct auth headers manually.
- `401 Unauthorized` = missing/invalid/expired token. `403 Forbidden` = authenticated principal lacks role/ownership.
- Roles (`user`, `moderator`, `admin`) are resolved server-side from PostgreSQL `user_roles`, never from client-supplied claims.

## 4. Secret Management & Security
- **Zero secrets in Flutter:** Never embed Firebase service-account JSON, JWT signing keys, Neon DB URLs, or Cloudinary API secrets in `apps/mobile`.
- **Ownership:** Every user-owned resource enforces `user_id = principal.id` server-side.
- **OTP:** Never store plain-text OTPs or log them; hash with TTL and attempt limits.

## 5. Agent Skill Discovery (`.agent/skills/`)
Load the relevant `SKILL.md` before starting any task (see `docs/architecture/AGENT_SKILL_INDEX.md`):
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

## 6. Testing & Completion Rules
- Never mark a milestone complete without running automated tests (`mvn test`, `flutter test`, `pytest -v`) and reporting actual observed results.
