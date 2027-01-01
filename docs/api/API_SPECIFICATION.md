# StreetLens — Backend REST API Specification

**Base URL:** `/api/v1`  
**Content-Type:** `application/json`  
**Auth Header:** `Authorization: Bearer <supabase_jwt>` (for protected endpoints)

---

## Standard Error Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid query parameter: lat",
    "details": []
  }
}
```

---

## 1. System Endpoints
| ID | Method | Path | Auth | Purpose |
|---|---|---|---|---|
| SYS-01 | `GET` | `/api/v1/health` | Public | Liveness check (`{ "status": "ok" }`) |
| SYS-02 | `GET` | `/api/v1/ready` | Public | Readiness check (verifies PostgreSQL/PostGIS connection) |
| SYS-03 | `GET` | `/api/v1/config` | Public | Returns `minSupportedVersion`, `pilotAreasCount`, `featureFlags` |

## 2. Public Geography Endpoints (Guest & Authenticated)
| ID | Method | Path | Auth | DB Tables | Purpose |
|---|---|---|---|---|---|
| GEO-01 | `GET` | `/api/v1/areas` | Public | `pilot_areas` | List active OMR pilot areas |
| GEO-02 | `GET` | `/api/v1/areas/:slug` | Public | `pilot_areas`, `data_quality_metrics` | Area detail & coverage summary |
| GEO-03 | `GET` | `/api/v1/streets/search` | Public | `roads`, `pilot_areas` | Search streets (`q`, `areaSlug`, `limit`, `offset`) |
| GEO-04 | `GET` | `/api/v1/streets/nearby` | Public | `roads`, `road_segments` | Nearby streets (`lat`, `lon`, `radiusM` max 2000) |
| GEO-05 | `GET` | `/api/v1/streets/:id` | Public | `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `user_reports` | Full street detail, infrastructure & approved reports |
| GEO-06 | `GET` | `/api/v1/segments/:id` | Public | `road_segments`, `pedestrian_segments`, `infrastructure_observations` | Segment detail & observation history |
| GEO-07 | `GET` | `/api/v1/map/geojson` | Public | `road_segments`, `crossings`, `user_reports` | GeoJSON FeatureCollection for bbox (`minLon,minLat,maxLon,maxLat`, `layers`) |

## 3. User Profile Endpoints (Authenticated: `user`)
| ID | Method | Path | Auth | DB Tables | Purpose |
|---|---|---|---|---|---|
| USR-01 | `GET` | `/api/v1/users/me` | JWT | `user_profiles`, `user_roles` | Get/provision current user profile & roles |
| USR-02 | `PATCH` | `/api/v1/users/me` | JWT | `user_profiles` | Update `display_name`, `preferred_area_id` |
| USR-03 | `DELETE` | `/api/v1/users/me` | JWT | `user_profiles`, `audit_logs` | Soft-delete profile & revoke Supabase Auth user |

## 4. Issue Reporting Endpoints (Authenticated: `user`)
| ID | Method | Path | Auth | DB Tables | Purpose |
|---|---|---|---|---|---|
| RPT-01 | `POST` | `/api/v1/reports` | JWT | `user_reports`, `report_status_history` | Create report (checks 50m/24h duplicate warning) |
| RPT-02 | `GET` | `/api/v1/reports/mine` | JWT | `user_reports` | List authenticated user's own reports (paginated) |
| RPT-03 | `GET` | `/api/v1/reports/:id` | JWT (Owner/Mod) | `user_reports`, `report_media`, `report_status_history` | Get report detail (ownership enforced) |
| RPT-04 | `PATCH` | `/api/v1/reports/:id` | JWT (Owner) | `user_reports` | Edit own `pending` report |
| RPT-05 | `DELETE` | `/api/v1/reports/:id` | JWT (Owner) | `user_reports` | Withdraw own `pending` report |
| RPT-06 | `POST` | `/api/v1/reports/:id/media` | JWT (Owner) | `report_media` | Upload photo (JPEG/PNG/WebP, max 5MB, max 3 per report) |
