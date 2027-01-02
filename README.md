# StreetLens

Mobile-first street intelligence and pedestrian exploration platform for OMR (Old Mahabalipuram Road), Chennai, Tamil Nadu, India.

**Status:** Documentation and agent-skill specifications validated (`validate_docs.py` + `unittest`). Local `apps/backend` P3-1 scaffold and Flyway `V1`..`V6` SQL migrations exist in the repository (**pending JDK 21 + Maven build/test verification**; runtime tests have **not** been executed yet). **P3-2 and all subsequent phases (`auth`, business APIs, `apps/mobile`, `apps/admin`, `data-pipeline`), cloud provisioning, and deployments remain BLOCKED pending separate explicit product-owner approval.**

## Mandatory Technology Stack
- **Mobile (`apps/mobile`):** Flutter, Dart, Material 3, Riverpod, GoRouter, Dio, `flutter_map`, `flutter_secure_storage`, Firebase Auth (Google Sign-In)
- **Backend (`apps/backend`):** Java 21 LTS, Spring Boot 3.x (Modular Monolith), Spring Security, Maven, Spring Data JPA, Hibernate, Flyway, `springdoc-openapi`, Firebase Admin SDK
- **Database:** Neon PostgreSQL + PostGIS (`EPSG:4326`) — *also stores persistent in-app notifications, preferences, device registrations & outboxes (Flyway `V1`..`V6` SQL files exist locally; **not** yet applied to any live database or Testcontainers run)*
- **Email & Push:** Brevo Transactional REST API (OTP + opt-in lifecycle emails) + existing Firebase project (Google Sign-In & **FCM HTTP v1** push delivery)
- **Backend Hosting Candidate:** OCI Always Free Ampere A1 (`ap-hyderabad-1` candidate; capacity/card/reclamation apply; Render rejected)
- **Web Admin (`apps/admin`):** React, Vite, TypeScript (static SPA on Cloudflare Pages)
- **Media Storage:** Cloudinary (backend-signed direct upload with independent server-side verification)
- **Data Pipeline (`data-pipeline`):** Python 3.11+ (`osmnx`, `geopandas`, `shapely`, `httpx`, `pandas`, `psycopg`)

## Authoritative Documentation
- [AGENTS.md](AGENTS.md) — Master agent rules and Phase 3 approval gate
- [PRD](docs/product/PRD.md) | [MVP Scope](docs/product/MVP_SCOPE.md) | [User Journeys](docs/product/USER_JOURNEYS.md) | [Acceptance Criteria](docs/product/ACCEPTANCE_CRITERIA.md) | [Traceability Matrix](docs/product/REQUIREMENT_TRACEABILITY_MATRIX.md)
- [Tech Stack & Auth Decisions](docs/architecture/TECH_STACK_AND_AUTH_DECISIONS.md) | [Auth & Authorization](docs/architecture/AUTHENTICATION_AND_AUTHORIZATION.md) | [Security Architecture](docs/architecture/SECURITY_ARCHITECTURE.md)
- [System Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md) | [Database Design](docs/architecture/DATABASE_DESIGN.md) | [Database Schema YAML](docs/architecture/database-schema-reference.yaml) | [Data Flow](docs/architecture/DATA_FLOW_AND_INTEGRATION.md)
- [API Specification](docs/api/API_SPECIFICATION.md) | [Admin API Specification](docs/api/ADMIN_API_SPECIFICATION.md) | [OpenAPI 3.0.3](docs/api/openapi.yaml)
- [Mobile Screen Specs](docs/ux/MOBILE_SCREEN_SPECIFICATIONS.md) | [Web Admin Screen Specs](docs/ux/WEB_ADMIN_SCREEN_SPECIFICATIONS.md) | [Navigation & Flows](docs/ux/NAVIGATION_AND_FLOWS.md) | [Design System](docs/ux/DESIGN_SYSTEM.md)
- [Data Collection](docs/data/DATA_COLLECTION_SPECIFICATION.md) | [Data Quality Rules](docs/data/DATA_QUALITY_RULES.md) | [Data Source Register](docs/data/DATA_SOURCE_REGISTER.md)
- [Implementation Roadmap](docs/implementation/IMPLEMENTATION_ROADMAP.md) | [Command Reference](docs/implementation/COMMAND_REFERENCE.md) | [Environment Setup](docs/implementation/ENVIRONMENT_SETUP.md) | [Agent Skill Index](docs/architecture/AGENT_SKILL_INDEX.md)

## Documentation Validation
Requires Python 3.11+ (repository baseline; `validate_docs.py` uses Python 3.9+ syntax) and the two packages in [tools/documentation-validation/requirements.txt](tools/documentation-validation/requirements.txt):
- `PyYAML>=6.0.2` — required by `validate_docs.py` (parses OpenAPI, database schema YAML, and skill frontmatter)
- `shapely>=2.0.6` — required by the geometry clipping test in `test_validate_docs.py` (uses geometry instance `.intersection()` methods; tested on `shapely 2.0.6` in a clean venv and `shapely 2.1.2` on Python `3.13.5`)

```powershell
python -m pip install -r tools/documentation-validation/requirements.txt
python tools/documentation-validation/validate_docs.py
python -m unittest discover -s tools/documentation-validation -v
```
