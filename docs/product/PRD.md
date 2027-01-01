# StreetLens — Product Requirements Document (PRD)

**Version:** 2.0.0 (Phase 2 — Full-Stack Specification)  
**Status:** Ready for Phase 2 Review  
**Target Platform:** Android (MVP), iOS-compatible architecture  
**Geographic Scope (Pilot):** OMR (Old Mahabalipuram Road), Chennai, Tamil Nadu, India  

---

## 1. Product Vision & Problem Statement
StreetLens is a mobile-first street intelligence and pedestrian exploration platform. Pedestrians, commuters, and persons with mobility needs along OMR (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur) lack reliable, honest pre-trip visibility into footpaths, crossings, surface conditions, and temporary obstructions.

## 2. Goals & Non-Goals
- **Goals:** Day-one utility from OpenStreetMap (OSM) baseline; guest-first exploration without login or GPS; honest representation of `unknown`/`not_mapped` attributes; authenticated community reporting with optional Cloudinary photos; moderated public map.
- **Non-Goals:** AI/CV obstruction detection, social following/leaderboards, inferring pedestrian crowding from vehicle traffic, claiming guaranteed wheelchair accessibility from incomplete OSM tags.

## 3. Target Users & Roles
- **Guest:** Unauthenticated user browsing areas, searching streets, viewing map layers, street details, freshness, and approved reports.
- **Registered User:** Authenticated via Firebase Google Sign-In or Backend Email OTP -> Spring Boot Application JWT. Can submit/edit/withdraw own reports, upload photos, manage profile, and delete account.
- **Moderator:** Reviews pending/flagged reports via Web Admin (`apps/admin`), approves/rejects/resolves/expires reports.
- **Administrator:** Manages pilot areas, data sources, collection runs, user roles, and audit logs.

## 4. Functional Requirements (Testably Identified)
- **GEO-001:** List active OMR pilot areas (`Perungudi`, `Kandhanchavadi`, `Thoraipakkam`, `Sholinganallur`, `Navalur`) without login.
- **GEO-002:** Debounced (300ms) street search within pilot bounds.
- **MAP-001:** Interactive `flutter_map` rendering footpaths, crossings, accessibility indicators, and approved obstruction reports.
- **MAP-002:** Honest evidence status badges (`present`, `absent`, `unknown`, `not_mapped`, `conflicting`) separated from freshness state (`current`, `aging`, `stale`, `unknown`) with source & `last_updated_at`.
- **AUTH-001:** Google Sign-In via Firebase Auth SDK -> `POST /api/v1/auth/firebase-exchange` -> Spring Boot Access JWT + Refresh Token.
- **AUTH-002:** Email OTP registration (6-digit, 10m TTL, max 5 attempts, 60s resend cooldown, hashed storage) -> `POST /api/v1/auth/otp/verify` -> Spring Boot Access JWT + Refresh Token.
- **AUTH-003:** Central Dio `AuthInterceptor` attaches `Authorization: Bearer <ACCESS_TOKEN>` and handles `401` single-flight refresh.
- **RPT-001 / RPT-08:** Draft-first issue reporting (`draft` -> optional 0–3 Cloudinary photos -> `POST /api/v1/reports/{id}/submit` -> `pending`).
- **RPT-002:** Users can edit/delete `draft` reports, and explicitly withdraw `pending` reports (`withdrawn`); `pending` reports cannot be edited.
- **MOD-001:** Moderators can approve, reject (with reason), flag, resolve, or expire reports via Web Admin.
- **OFF-001:** Offline banner, cached pilot areas & recent street details, explicit stale-data indicator, no silent report queuing.

## 5. Non-Functional Requirements
- **SEC-001:** Zero secrets in Flutter; server-side JWT verification; RBAC resolved from PostgreSQL `user_roles`; BOLA/IDOR prevented via `user_id = principal.id`.
- **PERF-001:** Map initial render < 2.0s; geography API p95 < 300ms.
- **A11Y-001:** WCAG AA contrast, >= 48x48dp touch targets, semantic labels, text scaling up to 200%.
