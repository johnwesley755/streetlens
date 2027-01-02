# StreetLens — PRD & Documentation Completion Report

> **HISTORICAL / SUPERSEDED (NON-AUTHORITATIVE)**  
> This early snapshot is preserved strictly for historical traceability and does **not** reflect the active StreetLens architecture. Specifically, its `Supabase Auth` and `Supabase Free Tier` references are **superseded** by the approved **Firebase Authentication (Google Sign-In) + backend Email OTP + RS256 Application JWT** and **Neon PostgreSQL + PostGIS** architecture documented in `AGENTS.md`, `docs/architecture/TECH_STACK_AND_AUTH_DECISIONS.md`, and `docs/api/openapi.yaml`.

**Date:** 2027-01-01  
**Status:** Documentation Package Complete (Ready for Milestone 2)

## 1. Traceability Matrix (MVP)

| Feature ID | Product Requirement | Screen | API Endpoint | Database Entity | Test ID | Milestone |
|---|---|---|---|---|---|---|
| MVP-01 | OSM Baseline Pipeline | N/A (Pipeline) | N/A | `roads`, `road_segments`, `pedestrian_segments`, `crossings` | `pytest` | M7, M8 |
| MVP-02 | Guest Map & Layers | `S-06` (`/map`) | `GET /api/v1/map/geojson` | `road_segments`, `crossings`, `user_reports` | `E2E-01` | M9 |
| MVP-03 | Area & Street Search | `S-04`, `S-05` | `GET /api/v1/areas`, `GET /api/v1/streets/search` | `pilot_areas`, `roads` | `SEC-08` | M9 |
| MVP-04 | Street & Infra Detail | `S-07` (`/streets/:id`) | `GET /api/v1/streets/:id` | `road_segments`, `infrastructure_observations` | `AC-02` | M10 |
| MVP-05 | Supabase Auth | `S-03` (`/auth/*`) | `GET /api/v1/users/me` | `user_profiles`, `user_roles` | `E2E-02` | M4, M6 |
| MVP-06 | Issue Reporting + Photo | `S-08` (`/reports/new`) | `POST /api/v1/reports`, `POST /api/v1/reports/:id/media` | `user_reports`, `report_media` | `SEC-07`, `E2E-03` | M11 |
| MVP-07 | My Reports & Tracking | `S-09` (`/reports`) | `GET /api/v1/reports/mine`, `PATCH/DELETE /reports/:id` | `user_reports`, `report_status_history` | `SEC-01` | M12 |
| MVP-08 | Profile & Deletion | `S-10` (`/profile`) | `PATCH/DELETE /api/v1/users/me` | `user_profiles`, `audit_logs` | `E2E-04` | M12 |
| MVP-09 | Web Admin Moderation | `apps/admin` | `/api/v1/moderation/*`, `/api/v1/admin/*` | `moderation_actions`, `audit_logs` | `SEC-03`, `SEC-04` | M13 |
| MVP-10 | Offline & Caching | All mobile screens | `GET /api/v1/config` | Local cache | `Offline widget tests` | M14 |

## 2. Completion Checklist
- **Completed:** Product PRD, MVP Scope, User Journeys, Acceptance Criteria, System/Database/Security/Auth/Deployment Architecture, ADRs, API & Admin API Specs, OpenAPI YAML, Data Collection/Source/Quality Docs, Design System, Navigation & Screen Specs, Testing Strategy, Security Test Matrix, E2E Scenarios, Implementation Roadmap, `AGENTS.md`, `README.md`, `.env.example`, and Agent Skills.
- **Partially Completed:** None.
- **Needs Verification:** Current Supabase Free Tier / Pro limits, Fly.io / Render pricing, and TomTom/Mapillary API quotas (marked `NEEDS VERIFICATION` in docs).
- **Not Included in MVP:** Mapillary imagery, TomTom traffic overlay, push notifications, offline map tile caching, AI/CV detection, social features.
