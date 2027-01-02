# StreetLens — Implementation Roadmap

> **Current Gate:** Documentation and agent-skill specifications are validated. Local `apps/backend` P3-1 scaffold and Flyway `V1`..`V6` SQL files exist (commit `a9839c8`, **pending JDK 21 + Maven build/test verification and P3-1 audit review**). **P3-2 and all subsequent implementation (`auth`, business APIs, `apps/mobile`, `apps/admin`, `data-pipeline`, live DB, cloud resources, deployments) remain BLOCKED pending separate explicit product-owner approval.**

## Phase 2 — Documentation & Specification Closure
1. **D1:** Final documentation, OpenAPI (`ADM-05`, `RPT-10`, `GEO-07` `0.15 deg` cap), DB schema YAML (`v2.2.0`, 26 tables), UX (`S-01`..`S-12`), testing specs, `.env.example`, and all 13 agent skills validated via `validate_docs.py` & `unittest`.
2. **D2:** **Phase 3 Approval Gate** — explicit product-owner authorization required per phase before implementing P3-2+, `apps/mobile`, `apps/admin`, `data-pipeline`, or cloud resources.

## Phase 3 — Application Development Roadmap (P3-1 Scaffold Exists; P3-2+ BLOCKED)
1. **P3-1 (Scaffold exists, unverified at runtime):** Spring Boot 3.4.3 foundation (`apps/backend`), Maven Surefire/Failsafe config, Flyway `V1`..`V6` SQL migrations (`ddl-auto=validate`). **Blocked on JDK 21 + Maven installation for `.\mvnw.cmd verify`.**
2. **M6–M8 (P3-2 — BLOCKED):** Firebase Admin SDK (`firebase-exchange`), Brevo Transactional Email API (`EmailProvider`, bounded sync OTP, `email_daily_usage` quota ledger), RS256 App JWT & refresh rotation.
3. **M9–M12:** Flutter foundation (`apps/mobile`), Google Sign-In, central Dio `AuthInterceptor`, guest browsing (`S-01`..`S-07` without login/GPS/push prompt).
4. **M13–M14:** Independent Python OSM/Overpass pipeline (`data-pipeline/`), `collection_runs`, `data_quality_metrics`.
5. **M15–M19:** Explore/search/map/street detail, draft-first reporting + Cloudinary signed uploads, `RPT-08`/`RPT-09`, profile & soft-delete cleanup.
6. **M20:** React + Vite + TypeScript Web Admin (`apps/admin` on Cloudflare Pages), moderation & admin operations.
7. **M21:** Offline handling & caching.
8. **M22:** Security testing (`SEC-01`..`SEC-22`).
9. **M23:** Notification API & PostgreSQL transactional outboxes (`NTF-01`..`NTF-08`, `email_outbox`, `notification_outbox`, `notification_deliveries`, `SKIP LOCKED` + lease/fencing).
10. **M24:** FCM HTTP v1 delivery (`UNREGISTERED` cleanup, encrypted tokens, minimal payloads).
11. **M25:** Flutter `firebase_messaging`, `S-11`/`S-12` notification centre/settings UX, deep links, logout/account-switch cleanup.
12. **M26:** OCI Always Free Ampere A1 (`ap-hyderabad-1` candidate) provisioning verification, domain purchase decision & Brevo DNS verification, Caddy TLS, hardening, backups, monitoring (`NEEDS QUALIFIED LEGAL REVIEW` before launch).
13. **M27:** End-to-end (`E2E-01`..`E2E-08`) & production release approval.
