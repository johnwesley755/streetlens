# StreetLens — Spring Boot REST API Specification (Phase 2)

**Base URL:** `/api/v1`  
**Auth Header:** `Authorization: Bearer <ACCESS_TOKEN>` (Backend-issued Application JWT)

---

## 1. Authentication Endpoints (Public)
| ID | Method | Path | Purpose |
|---|---|---|---|
| AUTH-01 | `POST` | `/api/v1/auth/otp/request` | Initiate Email OTP registration (60s cooldown, hashed OTP, 10m TTL) |
| AUTH-02 | `POST` | `/api/v1/auth/otp/verify` | Verify 6-digit OTP (max 5 attempts) -> issue Access JWT + Refresh Token |
| AUTH-03 | `POST` | `/api/v1/auth/otp/resend` | Resend Email OTP (enforces 60s cooldown) |
| AUTH-04 | `POST` | `/api/v1/auth/firebase-exchange` | Verify Firebase ID Token (Google Sign-In) -> issue Access JWT + Refresh Token |
| AUTH-05 | `POST` | `/api/v1/auth/refresh` | Rotate Refresh Token -> issue new Access JWT + Refresh Token |
| AUTH-06 | `POST` | `/api/v1/auth/logout` | Revoke Refresh Token in PostgreSQL |

## 2. System & Public Geography Endpoints (Public)
- `SYS-01` `GET /api/v1/health`, `SYS-02` `GET /api/v1/ready`, `SYS-03` `GET /api/v1/config`
- `GEO-01` `GET /api/v1/areas`, `GEO-02` `GET /api/v1/areas/{slug}`
- `GEO-03` `GET /api/v1/streets/search`, `GEO-04` `GET /api/v1/streets/nearby`
- `GEO-05` `GET /api/v1/streets/{id}`, `GEO-06` `GET /api/v1/segments/{id}`
- `GEO-07` `GET /api/v1/map/geojson`

## 3. User & Reporting Endpoints (Authenticated: `user`)
- `USR-01` `GET /api/v1/users/me`, `USR-02` `PATCH /api/v1/users/me`, `USR-03` `DELETE /api/v1/users/me`
- `RPT-01` `POST /api/v1/reports` (50m/24h duplicate warning)
- `RPT-02` `GET /api/v1/reports/mine`, `RPT-03` `GET /api/v1/reports/{id}`
- `RPT-04` `PATCH /api/v1/reports/{id}`, `RPT-05` `DELETE /api/v1/reports/{id}`
- `RPT-06` `POST /api/v1/reports/{id}/media/sign` (Cloudinary signed upload params)
- `RPT-07` `POST /api/v1/reports/{id}/media` (Confirm Cloudinary upload metadata)
