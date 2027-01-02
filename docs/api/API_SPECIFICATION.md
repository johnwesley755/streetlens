# StreetLens — Spring Boot REST API Specification

**Canonical Contract:** [openapi.yaml](openapi.yaml) (OpenAPI 3.0.3)  
**Base URL:** `/api/v1`  
**Auth Header:** `Authorization: Bearer <ACCESS_TOKEN>` (**RS256** Spring Boot Application JWT, `iss=streetlens-api`, `aud=streetlens-api`)  
**Standard Error JSON:** `{ "error": { "code": "STRING", "message": "STRING", "details": ["STRING"] } }`  
**Pagination:** `?page=0&size=20&sort=...` -> typed `Paginated*Response` (`content`, `page`, `size`, `totalElements`, `totalPages`)

---

## 1. System (Public)
- `SYS-01` `GET /api/v1/health` -> `200` `{ "status": "ok" }`
- `SYS-02` `GET /api/v1/ready` -> `200` `{ "status": "ready" }`
- `SYS-03` `GET /api/v1/config` -> `200` `{ "minSupportedVersion": "1.0.0" }`

## 2. Authentication (Public except Logout)
- `AUTH-01` `POST /api/v1/auth/otp/request` | Body: `OtpRequestRequest` | `202` (anti-enumeration), `429`
- `AUTH-02` `POST /api/v1/auth/otp/verify` | Body: `OtpVerifyRequest` | `200` `AuthTokensResponse`, `400`
- `AUTH-03` `POST /api/v1/auth/otp/resend` | Body: `OtpResendRequest` | `202`, `429` (60s cooldown)
- `AUTH-04` `POST /api/v1/auth/firebase-exchange` | Body: `FirebaseExchangeRequest` | `200` `AuthTokensResponse`, `401`, `409` (`ACCOUNT_EMAIL_CONFLICT` if email belongs to an Email OTP account; no silent linking)
- `AUTH-05` `POST /api/v1/auth/refresh` | Body: `RefreshTokenRequest` | `200` `AuthTokensResponse`, `401` (reuse revokes family)
- `AUTH-06` `POST /api/v1/auth/logout` | Auth: JWT | Body: `LogoutRequest` | `204`, `401`, `403`
- `AUTH-07` `POST /api/v1/auth/logout-all` | Auth: JWT | `204`, `401`, `403`

## 3. User Profile (Authenticated: `user`, `moderator`, `admin`)
- `USR-01` `GET /api/v1/users/me` -> `200` `UserProfileResponse`, `401`, `403`
- `USR-02` `PATCH /api/v1/users/me` | Body: `UserProfileUpdateRequest` -> `200` `UserProfileResponse`, `401`, `403`
- `USR-03` `DELETE /api/v1/users/me` -> `204` (soft-deletes/anonymizes profile, revokes all tokens, writes `audit_logs`), `401`, `403`

## 4. Geography (Public — No Login or GPS Required)
- `GEO-01` `GET /api/v1/areas` -> `200` `PilotAreaResponse[]`
- `GEO-02` `GET /api/v1/areas/{slug}` -> `200` `PilotAreaResponse`, `404`
- `GEO-08` `GET /api/v1/areas/{slug}/streets` (`?page=0&size=20&sort=name,asc|name,desc`; `page>=0`, `size 1..50`) -> `200` `PaginatedStreetsResponse`, `404`
- `GEO-03` `GET /api/v1/streets/search` (`?q=<min 2 chars>&areaSlug=<optional>&page=0&size=20&sort=name,asc|name,desc`; `page>=0`, `size 1..50`) -> `200` `PaginatedStreetsResponse`
- `GEO-04` `GET /api/v1/streets/nearby` (`?lat=&lon=&radiusM=500`, max `2000`) -> `200` `StreetResponse[]`
- `GEO-05` `GET /api/v1/streets/{id}` -> `200` `StreetDetailResponse` (includes `pilotAreaName`, `footpathStatus`, `accessibilityStatus`, `wheelchairAccess`, `tactilePaving`, `segments`, `crossings`, `sourceName`, `sourceModifiedAt`, `retrievedAt`, nullable `observedAt`, `freshnessState`, `approvedReports`), `404`
- `GEO-06` `GET /api/v1/segments/{id}` -> `200` `RoadSegmentResponse`, `404`
- `GEO-07` `GET /api/v1/map/geojson` (`?bbox=minLon,minLat,maxLon,maxLat&layers=footpaths,crossings,obstructions`) -> `200` `GeoJsonFeatureCollection`

## 5. Reports (Authenticated; Ownership Enforced)
- `RPT-01` `POST /api/v1/reports` | Body: `ReportCreateRequest` -> `201` `ReportResponse` (`status: draft`), `401`, `403`
- `RPT-02` `GET /api/v1/reports/mine` (`?page=0&size=20`; `page>=0`, `size 1..50`) -> `200` `PaginatedReportsResponse`, `401`, `403`
- `RPT-03` `GET /api/v1/reports/{id}` -> `200` `ReportDetailResponse` (**report owner only**; moderators/admins must use `GET /api/v1/moderation/reports/{id}`), `401`, `403`, `404`
- `RPT-04` `PATCH /api/v1/reports/{id}` | Body: `ReportUpdateRequest` (`draft` only; `pending` cannot be edited) -> `200` `ReportResponse`, `400`, `401`, `403`, `404`, `409`
- `RPT-05` `DELETE /api/v1/reports/{id}` (`draft` only; permanently deletes draft — NOT withdrawal) -> `204` (`Draft deleted`), `401`, `403`, `404`, `409`
- `RPT-06` `POST /api/v1/reports/{id}/media/sign` (`draft` only, max 3 photos) -> `200` `ReportMediaSignResponse`, `400`, `401`, `403`, `409`
- `RPT-07` `POST /api/v1/reports/{id}/media` | Body: `ReportMediaConfirmRequest` (`cloudinaryPublicId` only; backend independently verifies with Cloudinary) -> `201` `ReportResponse`, `400`, `401`, `403`, `409`
- `RPT-08` `POST /api/v1/reports/{id}/submit` (`draft` -> `pending`, 0–3 photos valid) -> `200` `ReportResponse`, `401`, `403`, `409`
- `RPT-09` `POST /api/v1/reports/{id}/withdraw` (`pending` -> `withdrawn`, appends `report_status_history`) -> `200` `ReportResponse`, `401`, `403`, `409`

## 6. Report State Machine (Authoritative)
Allowed states: `draft`, `pending`, `approved`, `rejected`, `flagged`, `resolved`, `expired`, `withdrawn`.

| From State | Allowed Transition | Actor | Endpoint | History & Audit |
|---|---|---|---|---|
| *(new)* | `draft` | Owner (`user`+) | `RPT-01` | `report_status_history` (`null -> draft`) |
| `draft` | `draft` (edit / media) | Owner | `RPT-04`, `RPT-06`, `RPT-07` | No state change |
| `draft` | *(deleted)* | Owner | `RPT-05` | Row deleted (`204 Draft deleted`) |
| `draft` | `pending` | Owner | `RPT-08` | `report_status_history` (`draft -> pending`) |
| `pending` | `withdrawn` | Owner | `RPT-09` | `report_status_history` (`pending -> withdrawn`) |
| `pending` | `approved` | Moderator/Admin | `MOD-03` | `moderation_actions`, `report_status_history`, `audit_logs` |
| `pending` | `rejected` | Moderator/Admin | `MOD-04` (reason required) | `moderation_actions`, `report_status_history`, `audit_logs` |
| `pending` | `flagged` | Moderator/Admin | `MOD-05` (reason required) | `moderation_actions`, `report_status_history`, `audit_logs` |
| `flagged` | `approved` | Moderator/Admin | `MOD-03` | `moderation_actions`, `report_status_history`, `audit_logs` |
| `flagged` | `rejected` | Moderator/Admin | `MOD-04` (reason required) | `moderation_actions`, `report_status_history`, `audit_logs` |
| `approved` | `resolved` | Moderator/Admin | `MOD-06` | `moderation_actions`, `report_status_history`, `audit_logs` |
| `approved` | `expired` | Moderator/Admin | `MOD-07` | `moderation_actions`, `report_status_history`, `audit_logs` |

- **Invalid transitions** (e.g., `PATCH`/`DELETE` on `pending`, `withdraw` on `draft`/`approved`, `approve` on `withdrawn`/`rejected`): return `409 Conflict`.
- **Concurrency:** Transitions run inside `@Transactional` with row-level lock (`SELECT ... FOR UPDATE`) or optimistic `@Version` to prevent double-submit or race conditions between owner withdrawal and moderator approval.
- **Public visibility:** Only `approved` reports appear on `GEO-05` (`approvedReports[]`) and `GEO-07` (`/map/geojson`).

## 7. Moderation & Administration
See [ADMIN_API_SPECIFICATION.md](ADMIN_API_SPECIFICATION.md) (`MOD-01`..`MOD-07`, `ADM-01`..`ADM-04`).
