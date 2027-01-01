# StreetLens — Acceptance Criteria

Every MVP feature must satisfy these verifiable criteria before release:

## AC-01: Guest Exploration & No Mandatory Login
- **Given** a fresh install with no account and denied location permission,
- **When** the user opens StreetLens and selects "Thoraipakkam" manually,
- **Then** the map renders OMR roads, footpath segments, crossings, and approved reports without prompting for login.

## AC-02: Honest Infrastructure Representation
- **Given** a road segment with no `wheelchair` or `tactile_paving` tags in OSM,
- **When** the user views Street Detail,
- **Then** the UI displays `Unknown` or `Not Mapped` (never `Accessible` or `Absent`), along with source (`OpenStreetMap`) and `last_updated_at`.

## AC-03: Authentication & Session Security
- **Given** an unverified or expired JWT,
- **When** a client calls `POST /api/v1/reports`,
- **Then** the backend returns `401 Unauthorized` and no report is created.

## AC-04: Report Submission & Ownership
- **Given** User A creates a report,
- **When** User B attempts `GET /api/v1/reports/:id`, `PATCH /api/v1/reports/:id`, or `DELETE /api/v1/reports/:id` for User A's `pending` report,
- **Then** the backend returns `403 Forbidden` (or `404` per policy) and logs the authorization failure.

## AC-05: Moderation Workflow
- **Given** a `pending` report,
- **When** a Moderator approves it via `POST /api/v1/moderation/reports/:id/approve`,
- **Then** the report status becomes `approved`, a `moderation_actions` row and `audit_logs` row are created, and the report appears in `GET /api/v1/map/geojson`.

## AC-06: Data Pipeline Independence
- **Given** an empty `user_reports` table,
- **When** the Python OSM collector and importer run for the 5 OMR pilot areas,
- **Then** `pilot_areas`, `roads`, `road_segments`, `pedestrian_segments`, `crossings`, and `collection_runs` are populated with valid PostGIS geometries.
