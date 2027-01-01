# StreetLens — Data Flow & Integration

## 1. Google Sign-In Flow
`Flutter` -> `Firebase Auth (Google)` -> `Firebase ID Token` -> `POST /api/v1/auth/firebase-exchange` -> `Spring Boot (Firebase Admin SDK verifies token)` -> `RS256 Access JWT + opaque Refresh Token` -> `flutter_secure_storage`.

## 2. Email OTP Flow (Registration & Login)
`Flutter` -> `POST /api/v1/auth/otp/request` (`202 Accepted` anti-enumeration) -> `Spring Boot (HMAC-SHA-256 hash stored, sends 6-digit OTP via SMTP)` -> `User enters 6-digit OTP` -> `POST /api/v1/auth/otp/verify` (constant-time verify, max 5 attempts) -> `RS256 Access JWT + opaque Refresh Token`.

## 3. Refresh Token Rotation Flow
`Flutter Dio AuthInterceptor (401 single-flight lock)` -> `POST /api/v1/auth/refresh` -> `Spring Boot (SELECT FOR UPDATE on SHA-256 hash; reuse revokes family_id)` -> `New RS256 Access JWT + New Refresh Token` -> Retry queued requests.

## 4. Draft-First Report & Cloudinary Signed Upload Flow
1. `Flutter` -> `POST /api/v1/reports` -> creates `user_reports` with `status = 'draft'` (invisible to moderation).
2. *(Optional edit/delete)* `PATCH /api/v1/reports/{id}` or `DELETE /api/v1/reports/{id}` (`draft` only).
3. *(Optional, 0–3 photos)* `POST /api/v1/reports/{id}/media/sign` -> Spring Boot verifies ownership & `draft` status, returns signed upload params (`folder = streetlens/reports/{reportId}`).
4. `Flutter` uploads image directly to Cloudinary.
5. `Flutter` -> `POST /api/v1/reports/{id}/media` sending **only** `{ "cloudinaryPublicId": "..." }` -> Spring Boot **independently verifies** asset with Cloudinary server-side credentials (folder, existence, MIME `JPEG/PNG/WebP`, size <= 5 MB, duplicate check) and saves `report_media`.
6. `Flutter` -> `POST /api/v1/reports/{id}/submit` -> atomically transitions `draft` -> `pending`, appends `report_status_history`, makes report visible to moderation.
7. *(Optional withdrawal while pending)* `POST /api/v1/reports/{id}/withdraw` -> transitions `pending` -> `withdrawn`, appends `report_status_history`.

## 5. Independent OSM Baseline Data Flow
`Python Pipeline (OSMnx + Overpass + GeoPandas + Shapely + Psycopg)` -> clips ways against the full 2D `pilot_area_polygon` loaded from DB column `pilot_areas.boundary` via `shapely.intersection(road_geom, pilot_area_polygon)` (never Shapely `.boundary` perimeter; `roads.geometry` as `MultiLineString`, `road_segments.geometry` as `LineString`, handling `GeometryCollection` linear extraction and skipping empty/0D touches; shared-boundary tie-break = smallest `slug`), validates `EPSG:4326` geometries -> idempotent **area-scoped** upsert with `NOT NULL` OSM IDs using composite `UNIQUE (pilot_area_id, osm_way_id)` / `(pilot_area_id, osm_node_id)` and deterministic `osm:{pilot_area_slug}:{osm_way_id}:seg:{geom_hash12}` / `source_ped_key` (never reassigns `pilot_area_id`) -> soft-deactivates vanished records for that `pilot_area_id` (`is_active = false`) **only after all 4 complete-snapshot gate conditions pass** inside one transaction (rejects HTTP `200` Overpass `"remark"` errors and aborts deactivation if `skipped_invalid_count > 0`) -> records `collection_runs` + `data_quality_metrics` (never overwrites `user_reports`).
