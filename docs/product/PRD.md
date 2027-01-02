# StreetLens — Product Requirements Document (PRD)

**Version:** 3.0.0 (Consolidated Closure)  
**Status:** Complete — awaiting product-owner review (**Phase 3 BLOCKED**)  
**Target Platform:** Android (MVP), iOS-compatible architecture  
**Geographic Scope (Pilot):** OMR (Old Mahabalipuram Road), Chennai, Tamil Nadu, India  

---

## 1. Product Vision & Problem Statement
StreetLens is a mobile-first street intelligence and pedestrian exploration platform. Pedestrians, commuters, and persons with mobility needs along OMR (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur) lack reliable, honest pre-trip visibility into footpaths, crossings, surface conditions, and temporary obstructions.

## 2. Goals & Non-Goals
- **Goals:** Day-one utility from OpenStreetMap (OSM) baseline; guest-first exploration without login or GPS; honest separation of infrastructure evidence and freshness; authenticated draft-first community reporting with optional Cloudinary photos; persistent PostgreSQL in-app notifications with opt-in FCM push and Brevo transactional emails; moderated public map via lightweight React Web Admin.
- **Non-Goals:** AI/CV obstruction detection, social following/leaderboards, inferring pedestrian crowding from vehicle traffic, claiming guaranteed wheelchair accessibility from incomplete OSM tags, real-time claims on periodic OSM data.

## 3. Target Users & Roles
- **Guest:** Unauthenticated user browsing pilot areas, selecting areas manually without GPS, searching streets, viewing map layers, street details, freshness, and approved reports.
- **Registered User:** Authenticated via Firebase Google Sign-In or backend Email OTP -> RS256 Spring Boot Application JWT. Can create/edit/delete `draft` reports, upload 0–3 verified Cloudinary photos, submit drafts (`pending`), explicitly withdraw `pending` reports (`withdrawn`), manage profile, and delete account.
- **Moderator:** Reviews `pending`/`flagged` reports via Web Admin (`apps/admin`), approves, rejects (mandatory reason), flags (mandatory reason), resolves, or expires reports.
- **Administrator:** Views collection runs, data quality metrics, and audit logs; manages user roles (`user_roles`).

## 4. Functional Requirements (Testably Identified)

### Geography & Map Exploration
- **GEO-001:** List the 5 active OMR pilot areas (`Perungudi`, `Kandhanchavadi`, `Thoraipakkam`, `Sholinganallur`, `Navalur`) and browse area-scoped paginated streets (`GET /api/v1/areas/{slug}/streets`, `GEO-08`) without login or GPS.
- **GEO-002:** Debounced (300ms) street search within pilot bounds (`GET /api/v1/streets/search`) and optional coordinate-based nearby lookup (`GET /api/v1/streets/nearby`).
- **MAP-001:** Interactive `flutter_map` rendering footpaths, crossings, accessibility indicators, and approved obstruction reports (`GET /api/v1/map/geojson`).
- **MAP-002:** Honest evidence status badges (`present`, `absent`, `unknown`, `not_mapped`, `conflicting`) strictly separated from freshness state (`current`, `aging`, `stale`, `unknown`), with source attribution (`OpenStreetMap contributors`) and observation timestamp on Street Detail (`GET /api/v1/streets/{id}`).

### Authentication & Sessions
- **AUTH-001:** Google Sign-In via Firebase Auth SDK -> `POST /api/v1/auth/firebase-exchange` -> Spring Boot verifies via Firebase Admin SDK -> issues RS256 Access JWT (`iss=streetlens-api`, `aud=streetlens-api`, 15m TTL) + opaque Refresh Token.
- **AUTH-002:** Backend Email OTP registration and login (6-digit `SecureRandom`, keyed HMAC-SHA-256, 10m TTL, max 5 attempts, 60s resend cooldown, single-use, anti-enumeration `202`) -> `POST /api/v1/auth/otp/verify` -> issues RS256 Access JWT + opaque Refresh Token.
- **AUTH-003:** Central Flutter Dio `AuthInterceptor` attaches `Authorization: Bearer <ACCESS_TOKEN>` automatically, performs single-flight `401` refresh (`POST /api/v1/auth/refresh`) with token-family reuse detection, and supports explicit logout (`POST /api/v1/auth/logout`) and logout-all (`POST /api/v1/auth/logout-all`).

### User Profile
- **USR-001:** Authenticated users can view/update own profile (`displayName`, `preferredAreaId`) and delete account (`DELETE /api/v1/users/me`), which soft-deletes/anonymizes `user_profiles`, revokes all refresh tokens, and removes Firebase identity if present.

### Reporting & Media Lifecycle (Draft-First)
- **RPT-001:** Authenticated users can create a `draft` report (`POST /api/v1/reports`: location pin, 7 categories, 10–500 char description, 50m/24h duplicate warning), optionally attach 0–3 photos (`JPEG`/`PNG`/`WebP`, <= 5 MB each) via backend-signed Cloudinary upload (`RPT-06`) and independent server-side asset verification (`RPT-07`), and edit (`RPT-04`) or delete (`RPT-05`) their own `draft`.
- **RPT-08:** Explicit draft submission (`POST /api/v1/reports/{id}/submit`) atomically transitions `draft` -> `pending`, appends `report_status_history`, and makes the report visible to moderation. Zero-photo reports are valid.
- **RPT-09:** Explicit pending withdrawal (`POST /api/v1/reports/{id}/withdraw`): the report owner may withdraw their own `pending` report, transitioning `pending` -> `withdrawn` and recording `report_status_history`. `pending` reports **cannot** be edited or deleted as drafts (`409 Conflict`). Ownership is enforced server-side (`403 Forbidden`).

### Moderation, Operations & Data Pipeline
- **MOD-001:** Moderators can list `pending`/`flagged` queues, inspect `ModerationReportResponse` with media previews and history, and approve, reject (mandatory reason), flag (mandatory reason), resolve, or expire reports via Web Admin (`apps/admin`). Only `approved` reports appear publicly.
- **ADM-001:** Administrators can inspect Python OSM collection runs (`ADM-01`), data quality metrics (`ADM-02`), immutable audit logs (`ADM-03`), and manage user roles in PostgreSQL `user_roles` (`ADM-04`).
- **DATA-001:** Independent Python OSM/Overpass pipeline (`data-pipeline/`) collects, normalizes, validates `EPSG:4326` geometries, and idempotently imports baseline infrastructure without overwriting `user_reports`.

### Notifications & Transactional Email
- **NOTIF-001:** Authenticated users have a persistent PostgreSQL-backed in-app notification centre (`S-11`, `GET /api/v1/notifications`, `GET /api/v1/notifications/unread-count`, `PATCH /api/v1/notifications/{id}/read`, `POST /api/v1/notifications/read-all`) covering canonical report lifecycle transitions (`report_submitted`, `report_approved`, `report_rejected`, `report_flagged`, `report_resolved`, `report_expired`), plus opt-in notification preferences (`S-12`, `pushEnabled` and `emailReportsEnabled` both defaulting to `false`). Owner-initiated `pending -> withdrawn` (`RPT-09`) produces no redundant notification. Guests browse without login or notification prompts.
- **NOTIF-002:** Reuses the existing Firebase project via **FCM HTTP v1 / Admin SDK** for optional push delivery (per-device tracking, encrypted token storage with keyed HMAC fingerprint, contextual Android 13+ permission opt-in, iOS APNs support, duplicate-display prevention, `UNREGISTERED`-only token cleanup, logout/account-switch detachment, and explicit soft-delete cleanup).
- **EMAIL-001:** **Brevo Transactional REST API** (`POST https://api.brevo.com/v3/smtp/email`) delivers mandatory Email OTP (bounded synchronous delivery; zero OTP material stored in DB/outbox) and opt-in non-OTP report lifecycle emails (`email_outbox` with `headers.idempotencyKey` 30-min TTL and atomic `email_daily_usage` quota ledger prioritizing OTP within the 300/day free quota).

### Offline & Non-Functional Requirements
- **OFF-001:** Offline banner, cached pilot areas & recent street details, explicit stale-data indicator, no silent report queuing.
- **SEC-001:** Zero secrets in clients; RS256 server-side JWT verification; PostgreSQL `user_roles` as sole RBAC authority; BOLA/IDOR prevented via `user_id = principal.id`; independent Cloudinary asset verification.
- **PERF-001:** Map initial render < 2.0s; geography API p95 < 300ms (targets to verify during Phase 3+).
- **A11Y-001:** WCAG AA contrast, >= 48x48dp touch targets, semantic labels, text scaling up to 200%.
