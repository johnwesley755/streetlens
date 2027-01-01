# StreetLens — Mobile Screen-by-Screen Specifications (Phase 2)

Every MVP screen is specified below with route, roles, layout, APIs, states, and data mapping.

---

## S-01: Splash & Initialisation (`/splash`)
- **Roles:** All
- **Behaviour:** Calls `GET /api/v1/config`, checks `flutter_secure_storage` for Application Access JWT & Refresh Token. If refresh token exists, attempts silent refresh (`POST /api/v1/auth/refresh`). Routes to `/welcome` (first launch) or `/explore`.
- **Offline/Error:** Falls back to cached config and routes to `/explore` with offline banner.

## S-02: Welcome & Location Permission (`/welcome`, `/permissions/location`)
- **Roles:** Guest
- **Behaviour:** Explains StreetLens OMR pilot. "Continue as Guest" -> Location Permission explanation. Denying GPS never blocks app; user picks one of the 5 OMR areas manually.

## S-03: Authentication Screens (`/auth/login`, `/auth/register`, `/auth/otp-verify`)
- **Google Sign-In (`/auth/login`):** Uses `firebase_auth` + `google_sign_in` to get Firebase ID token, then calls `POST /api/v1/auth/firebase-exchange` -> stores Application Access JWT + Refresh Token in `flutter_secure_storage` -> calls `GET /api/v1/users/me`.
- **Email OTP Registration (`/auth/register`, `/auth/otp-verify`):**
  - Step 1: Enter `email` and `displayName` -> `POST /api/v1/auth/otp/request`.
  - Step 2: Enter 6-digit OTP (10-min TTL, max 5 attempts, 60s resend cooldown) -> `POST /api/v1/auth/otp/verify` -> stores Application Access JWT + Refresh Token.

## S-04: Home / Explore (`/explore`)
- **Roles:** Guest, User
- **Layout:** Top Search Bar -> Pilot Area Chips (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur) -> Area Coverage Card -> Nearby Streets List.
- **APIs:** `GET /api/v1/areas`, `GET /api/v1/areas/:slug`, `GET /api/v1/areas/:slug/streets` (`GEO-08`, no GPS required).
- **Data Mapping:**

| Component | API Field | Endpoint | Database Source | Fallback |
|---|---|---|---|---|
| Area Chips | `name`, `slug` | `GET /api/v1/areas` | `pilot_areas` | Cached 5 OMR areas |
| Coverage Card | `mappedFootpathPercentage` | `GET /api/v1/areas/:slug` | `data_quality_metrics` | `"Data pending"` |
| Area Streets List | `name`, `highwayType` | `GET /api/v1/areas/:slug/streets` | `roads` | `"No mapped streets yet"` |

## S-05: Search (`/search`)
- **Roles:** Guest, User
- **Behaviour:** 300ms debounced `GET /api/v1/streets/search?q=...`, local recent searches (max 10), empty state `"No streets found in OMR pilot"`.

## S-06: Interactive Map (`/map`)
- **Roles:** Guest, User
- **Layers:** Footpaths (ON), Crossings (ON), Obstructions (ON), Accessibility (OFF).
- **APIs:** `GET /api/v1/map/geojson?bbox=...&layers=...`
- **Behaviour:** Tapping a polyline/marker opens a bottom sheet summary with "View Street Details" and "+ Report Issue".

## S-07: Street Detail (`/streets/:id`)
- **Roles:** Guest, User
- **APIs:** `GET /api/v1/streets/:id`
- **Data Mapping:**

| Component | API Field | Endpoint | Database Source | Fallback |
|---|---|---|---|---|
| Header | `name`, `pilotAreaName` | `GET /api/v1/streets/:id` | `roads`, `pilot_areas` | `"Unnamed Road"` |
| Footpath Badge | `footpathStatus` | `GET /api/v1/streets/:id` | `road_segments` | `"Unknown"` |
| Accessibility | `accessibilityStatus`, `tactilePaving` | `GET /api/v1/streets/:id` | `pedestrian_segments` | `"Not Mapped"` |
| Freshness | `sourceName`, `observedAt` | `GET /api/v1/streets/:id` | `infrastructure_observations` | `"OpenStreetMap"` |
| Active Issues | `approvedReports[]` | `GET /api/v1/streets/:id` | `user_reports` | `"No active reports"` |

## S-08: Issue Reporting Workflow (`/reports/new`)
- **Roles:** User (Authenticated)
- **Steps:** 1. Location Pin (GPS or map drag) -> 2. Category (7 enums) -> 3. Description (10–500 chars) -> 4. Create Draft (`POST /api/v1/reports`) -> 5. Optional Photos (0–3, max 5MB: `POST /api/v1/reports/:id/media/sign` -> Cloudinary upload -> `POST /api/v1/reports/:id/media` with `cloudinaryPublicId`) -> 6. Review & Duplicate Warning -> 7. Submit (`POST /api/v1/reports/:id/submit`).

## S-09: My Reports & Report Detail (`/reports`, `/reports/:id`)
- **Roles:** User (Owner only)
- **APIs:** `GET /api/v1/reports/mine`, `GET /api/v1/reports/:id`, `PATCH /api/v1/reports/:id` (`draft` only), `DELETE /api/v1/reports/:id` (`draft` only), `POST /api/v1/reports/:id/withdraw` (`pending` -> `withdrawn`).
- **Behaviour:** Shows status timeline; allows edit/delete only when `status == 'draft'`, and explicit withdrawal when `status == 'pending'`.

## S-10: Profile & Account Settings (`/profile`, `/profile/edit`, `/profile/delete`)
- **Roles:** User
- **APIs:** `GET /api/v1/users/me`, `PATCH /api/v1/users/me`, `DELETE /api/v1/users/me`, `POST /api/v1/auth/logout`.
- **Behaviour:** Logout revokes refresh token on backend, clears `flutter_secure_storage`, signs out of Firebase, and routes to `/explore` as Guest.
