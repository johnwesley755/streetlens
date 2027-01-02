# StreetLens — Implementation Roadmap

> **Current Gate:** Documentation and agent-skill specification updates are validated below. **Phase 3 application implementation has NOT started and remains BLOCKED pending separate explicit product-owner approval.**

## Phase 2 — Documentation & Specification Closure
1. **D1:** Final documentation, OpenAPI, DB schema YAML (`V1`..`V6` planned), UX (`S-01`..`S-12`), testing specs, `.env.example`, and all 13 agent skills validated via `validate_docs.py` & `unittest`.
2. **D2:** **Phase 3 Approval Gate** — explicit product-owner authorization required before creating any application directories, code, SQL migrations, or cloud resources.

## Phase 3 — Application Development Roadmap (BLOCKED — Post-Approval Only)
1. **M2–M5:** Dev environment, Neon PostgreSQL + PostGIS verification, Spring Boot 3.x foundation (`apps/backend`), Flyway `V1`..`V6` migrations (`ddl-auto=validate`).
2. **M6–M8:** Firebase Admin SDK (`firebase-exchange`), Brevo Transactional Email API (`EmailProvider`, bounded sync OTP, `email_daily_usage` quota ledger), RS256 App JWT & refresh rotation.
3. **M9–M12:** Flutter foundation (`apps/mobile`), Google Sign-In, central Dio `AuthInterceptor`, guest browsing (`S-01`..`S-07` without login/GPS/push prompt).
4. **M13–M14:** Independent Python OSM/Overpass pipeline (`data-pipeline/`), `collection_runs`, `data_quality_metrics`.
5. **M15–M19:** Explore/search/map/street detail, draft-first reporting + Cloudinary signed uploads, `RPT-08`/`RPT-09`, profile & soft-delete cleanup.
6. **M20:** React + Vite + TypeScript Web Admin (`apps/admin` on Cloudflare Pages), moderation & admin operations.
7. **M21:** Offline handling & caching.
8. **M22:** Security testing (`SEC-01`..`SEC-20`).
9. **M23:** Notification API & PostgreSQL transactional outboxes (`NTF-01`..`NTF-08`, `email_outbox`, `notification_outbox`, `notification_deliveries`, `SKIP LOCKED` + lease/fencing).
10. **M24:** FCM HTTP v1 delivery (`UNREGISTERED` cleanup, encrypted tokens, minimal payloads).
11. **M25:** Flutter `firebase_messaging`, `S-11`/`S-12` notification centre/settings UX, deep links, logout/account-switch cleanup.
12. **M26:** OCI Always Free Ampere A1 (`ap-hyderabad-1` candidate) provisioning verification, domain purchase decision & Brevo DNS verification, Caddy TLS, hardening, backups, monitoring (`NEEDS QUALIFIED LEGAL REVIEW` before launch).
13. **M27:** End-to-end (`E2E-01`..`E2E-08`) & production release approval.
