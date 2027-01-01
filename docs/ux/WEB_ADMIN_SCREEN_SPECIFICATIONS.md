# StreetLens — Web Admin Screen Specifications (`apps/admin`)

**Stack:** React + Vite + TypeScript (static SPA).  
**Auth:** Same RS256 Spring Boot Application JWT (`Authorization: Bearer <ACCESS_TOKEN>`, `aud=streetlens-api`).  
**Security Rule:** Frontend route guards are **UI convenience only**. Spring Security enforces `moderator` / `admin` roles from PostgreSQL `user_roles` on every request (`401` / `403`).

---

## 1. Admin Login (`/login`)
- **Role:** Public.
- **Components:** Google Sign-In button (`firebase_auth` -> `POST /api/v1/auth/firebase-exchange`) + Email OTP form (`POST /api/v1/auth/otp/request`, `POST /api/v1/auth/otp/verify`), inline errors.
- **Validation & States:** Valid email / 6-digit OTP; Loading spinner; `401` invalid token; `403` insufficient role (`moderator` or `admin` required) -> signs out and shows access-denied message.

## 2. Moderator Dashboard (`/`)
- **Role:** `moderator`, `admin`.
- **APIs:** `GET /api/v1/moderation/reports?status=pending&page=0&size=1`, `GET /api/v1/moderation/reports?status=flagged&page=0&size=1`.
- **Components:** Summary cards (Pending count, Flagged count), quick links to Queues, recent activity link.
- **States:** Loading skeletons, Empty ("Queue is clear"), Error with retry, `403` redirect.

## 3. Pending Report Queue (`/queue?status=pending`) & 4. Flagged Report Queue (`/queue?status=flagged`)
- **Role:** `moderator`, `admin`.
- **API:** `GET /api/v1/moderation/reports?status={pending|flagged}&page={p}&size=20` (`PaginatedModerationReportsResponse`).
- **Components:** Status tab toggle (`pending` / `flagged`), sortable table (Category, Area, Reporter Display Name, Created At, Photo count), pagination controls, row click -> `/reports/:id`.
- **States:** Loading, Empty ("No reports awaiting review"), Error, `401`/`403`.

## 5. Report Review (`/reports/:id`) & 6. Media Preview
- **Role:** `moderator`, `admin`.
- **API:** `GET /api/v1/moderation/reports/{id}` (`ModerationReportResponse`: includes `lat`, `lon`, `category`, `description`, `status`, `reporterDisplayName`, `mediaUrls[]`, `statusHistory[]`, `moderationActions[]`).
- **Components:** Report metadata card, embedded mini-map pin (`lat`, `lon`), lightbox **Media Preview** gallery for `mediaUrls[]` (lazy-loaded), immutable `statusHistory[]` timeline, previous `moderationActions[]` log, action bar.
- **Privacy Rule:** Never displays reporter email, Firebase UID, or raw tokens.
- **States:** Loading, `404` Not Found, `403` Forbidden, Error retry.

## 7. Moderation Actions (Approve / Reject / Flag / Resolve / Expire)
- **Role:** `moderator`, `admin`.
- **APIs & Validation:**
  - **Approve (`MOD-03`):** `POST /api/v1/moderation/reports/{id}/approve` (`ModerationActionRequest`, optional `comment`). Valid from `pending`, `flagged`. Confirmation dialog.
  - **Reject (`MOD-04`):** `POST /api/v1/moderation/reports/{id}/reject` (`RejectReportRequest`, **required** `reason` 5–300 chars). Valid from `pending`, `flagged`. Confirmation dialog.
  - **Flag (`MOD-05`):** `POST /api/v1/moderation/reports/{id}/flag` (`FlagReportRequest`, **required** `reason` 5–300 chars). Valid from `pending`. Confirmation dialog.
  - **Resolve (`MOD-06`):** `POST /api/v1/moderation/reports/{id}/resolve` (`ModerationActionRequest`, optional `comment`). Valid from `approved`.
  - **Expire (`MOD-07`):** `POST /api/v1/moderation/reports/{id}/expire` (`ModerationActionRequest`, optional `comment`). Valid from `approved`.
- **Feedback & States:** Disabled during request; toast on `200` success; `400` validation error inline; `409 Conflict` banner (e.g., owner withdrew report concurrently) with auto-refresh prompt.

## 8. Collection Run History (`/admin/collection-runs`)
- **Role:** `admin` only (`403` for `moderator`).
- **API:** `GET /api/v1/admin/collection-runs?page=0&size=20` (`PaginatedCollectionRunsResponse`).
- **Components:** Paginated table (Run ID, Status badge `running|success|partial|failed`, Records Processed, Started At), error summary drawer.
- **States:** Loading, Empty, Error, `403`.

## 9. Data Quality Dashboard (`/admin/data-quality`)
- **Role:** `admin` only.
- **API:** `GET /api/v1/admin/data-quality?areaSlug=` (`DataQualityMetricsResponse[]`).
- **Components:** Area filter dropdown (5 OMR areas), coverage cards (`mappedFootpathPercentage`, `totalSegments`), note explaining `unknown`/`not_mapped` are excluded from `absent`.
- **States:** Loading, Empty ("No metrics computed yet"), Error, `403`.

## 10. Audit Log Browser (`/admin/audit-logs`)
- **Role:** `admin` only.
- **API:** `GET /api/v1/admin/audit-logs?page=0&size=50` (`PaginatedAuditLogsResponse`).
- **Components:** Paginated read-only table (Timestamp UTC, Actor ID, Action, Target Type/ID), expand metadata JSON drawer.
- **States:** Loading, Empty, Error, `403`.

## 11. User Role Management (`/admin/users`)
- **Role:** `admin` only.
- **API:** `PATCH /api/v1/admin/users/{id}/roles` (`UserRoleUpdateRequest` -> `UserRolesResponse`).
- **Components:** Search/input user UUID, role checkboxes (`user`, `moderator`, `admin`), confirmation dialog before granting/revoking `moderator`/`admin`.
- **Validation & States:** At least one valid role required; Loading, `400` validation error, `403` Forbidden, Success toast.
- **Responsive Behaviour:** Desktop-first layout (`>= 1024px`); horizontal scroll fallback on tables below `768px`.
