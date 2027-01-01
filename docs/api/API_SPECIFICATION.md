# StreetLens — Spring Boot REST API Specification (Phase 2.2)

**Base URL:** `/api/v1`  
**Auth Header:** `Authorization: Bearer <ACCESS_TOKEN>` (Spring Boot Application JWT)  
**Standard Error JSON:** `{ "error": { "code": "STRING", "message": "STRING", "details": ["STRING"] } }`  
**Pagination:** `?page=0&size=20` -> `{ "content": [], "page": 0, "size": 20, "totalElements": 0, "totalPages": 0 }`

---

## 1. System (Public)
- `SYS-01` `GET /api/v1/health` -> `200` `{ "status": "ok" }`
- `SYS-02` `GET /api/v1/ready` -> `200` `{ "status": "ready", "database": "up" }`
- `SYS-03` `GET /api/v1/config` -> `200` `{ "minSupportedVersion": "1.0.0", "maxPhotoSizeBytes": 5242880, "maxPhotosPerReport": 3 }`

## 2. Authentication (Public except Logout)
- `AUTH-01` `POST /api/v1/auth/otp/request` | Body: `{ "email": "email", "displayName": "string?" }` | `202` (anti-enumeration), `429`
- `AUTH-02` `POST /api/v1/auth/otp/verify` | Body: `{ "email": "email", "otp": "6-digit" }` | `200` `AuthTokensResponse`, `400`, `429`
- `AUTH-03` `POST /api/v1/auth/otp/resend` | Body: `{ "email": "email" }` | `202`, `429` (60s cooldown)
- `AUTH-04` `POST /api/v1/auth/firebase-exchange` | Body: `{ "idToken": "string" }` | `200` `AuthTokensResponse`, `401`
- `AUTH-05` `POST /api/v1/auth/refresh` | Body: `{ "refreshToken": "string" }` | `200` `AuthTokensResponse`, `401` (reuse revokes family)
- `AUTH-06` `POST /api/v1/auth/logout` | Auth: JWT | Body: `{ "refreshToken": "string" }` | `204`, `401`
- `AUTH-07` `POST /api/v1/auth/logout-all` | Auth: JWT | `204`, `401`

## 3. User Profile (Authenticated: `user`)
- `USR-01` `GET /api/v1/users/me` -> `200` `UserProfileResponse`
- `USR-02` `PATCH /api/v1/users/me` | Body: `{ "displayName": "string?", "preferredAreaId": "uuid?" }` -> `200` `UserProfileResponse`
- `USR-03` `DELETE /api/v1/users/me` -> `204` (soft-deletes profile, revokes all tokens, writes `audit_logs`)

## 4. Geography (Public)
- `GEO-01` `GET /api/v1/areas` -> `200`
- `GEO-02` `GET /api/v1/areas/{slug}` -> `200`, `404`
- `GEO-08` `GET /api/v1/areas/{slug}/streets` (`?page=0&size=20&sort=name,asc`) -> `200` `PaginatedStreetsResponse` (Guest area browsing without GPS)
- `GEO-03` `GET /api/v1/streets/search` (`?q=&areaSlug=&page=0&size=20`) -> `200`
- `GEO-04` `GET /api/v1/streets/nearby` (`?lat=&lon=&radiusM=500`) -> `200`
- `GEO-05` `GET /api/v1/streets/{id}` -> `200`, `404`
- `GEO-06` `GET /api/v1/segments/{id}` -> `200`, `404`
- `GEO-07` `GET /api/v1/map/geojson` (`?bbox=minLon,minLat,maxLon,maxLat&layers=footpaths,crossings,obstructions`) -> `200` GeoJSON FeatureCollection

## 5. Reports (Authenticated: `user`, Ownership enforced)
- `RPT-01` `POST /api/v1/reports` | Body: `ReportCreateRequest` -> `201` `ReportResponse` (`status: draft`)
- `RPT-02` `GET /api/v1/reports/mine` (`?page=0&size=20`) -> `200` `PaginatedReportsResponse`
- `RPT-03` `GET /api/v1/reports/{id}` -> `200`, `403`, `404`
- `RPT-04` `PATCH /api/v1/reports/{id}` (only `draft`; `pending` cannot be edited) -> `200`, `403`, `409`
- `RPT-05` `DELETE /api/v1/reports/{id}` (only `draft`) -> `204`, `403`, `409`
- `RPT-09` `POST /api/v1/reports/{id}/withdraw` (only `pending` -> `withdrawn`) -> `200` `ReportResponse`, `403`, `409`
- `RPT-06` `POST /api/v1/reports/{id}/media/sign` -> `200` `ReportMediaSignResponse` (`draft` only), `403`
- `RPT-07` `POST /api/v1/reports/{id}/media` | Body: `ReportMediaConfirmRequest` -> `201` `ReportResponse` (backend independently verifies asset with Cloudinary), `400`, `403`
- `RPT-08` `POST /api/v1/reports/{id}/submit` -> `200` `ReportResponse` (`draft` -> `pending`), `403`, `409`

## 6. Moderation & Administration
See [ADMIN_API_SPECIFICATION.md](ADMIN_API_SPECIFICATION.md) (`MOD-01`..`MOD-07`, `ADM-01`..`ADM-04`).
