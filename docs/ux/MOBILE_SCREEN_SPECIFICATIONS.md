# StreetLens — Mobile Screen-by-Screen Specifications

Every MVP screen is specified below with route, roles, layout, APIs, states, and data mapping.

---

## S-01: Splash & Initialisation (`/splash`)
- **Roles:** All
- **Behaviour:** Loads `/api/v1/config`, checks `supabase_flutter` session, routes to `/welcome` (first launch) or `/explore`.
- **Offline/Error:** If `/api/v1/config` fails, falls back to cached config and routes to `/explore` with offline banner.

## S-02: Welcome & Location Permission (`/welcome`, `/permissions/location`)
- **Roles:** Guest
- **Behaviour:** Explains StreetLens OMR pilot. "Continue as Guest" -> Location Permission explanation. Denying GPS never blocks app; user picks one of the 5 OMR areas manually.

## S-03: Authentication Screens (`/auth/login`, `/auth/register`, `/auth/verify-email`, `/auth/forgot-password`)
- **Provider:** `supabase_flutter` (`signInWithPassword`, `signUp`, `resetPasswordForEmail`).
- **Validation:** Email format, Password >= 8 chars (1 uppercase, 1 number).
- **Post-Login:** Calls `GET /api/v1/users/me` to sync/provision `user_profiles`.

## S-04: Home / Explore (`/explore`)
- **Roles:** Guest, User
- **Layout:** Top Search Bar -> Pilot Area Chips (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur) -> Area Coverage Card -> Nearby Streets List.
- **APIs:** `GET /api/v1/areas`, `GET /api/v1/areas/:slug`, `GET /api/v1/streets/nearby`.
- **Data Mapping:**

| UI Component | Data Field | API Source | Fallback |
|---|---|---|---|
| Area Chips | `name`, `slug` | `GET /api/v1/areas` | Cached 5 OMR areas |
| Coverage Card | `mapped_footpath_pct` | `GET /api/v1/areas/:slug` | `"Data pending"` |
| Nearby List | `name`, `footpath_status` | `GET /api/v1/streets/nearby` | `"Enable GPS or select area"` |

## S-05: Search (`/search`)
- **Roles:** Guest, User
- **Behaviour:** 300ms debounced `GET /api/v1/streets/search?q=...`, local recent searches (max 10), empty state with "No streets found in OMR pilot".

## S-06: Interactive Map (`/map`)
- **Roles:** Guest, User
- **Layers:** Footpaths (default ON), Crossings (default ON), Obstructions (default ON), Accessibility (default OFF).
- **APIs:** `GET /api/v1/map/geojson?bbox=...&layers=...`
- **Behaviour:** Tapping a polyline/marker opens a bottom sheet summary with "View Street Details" and "+ Report Issue".

## S-07: Street Detail (`/streets/:id`)
- **Roles:** Guest, User
- **APIs:** `GET /api/v1/streets/:id`
- **Data Mapping:**

| UI Component | Data Field | API Source | Fallback |
|---|---|---|---|
| Header | `road.name`, `pilot_area.name` | `GET /api/v1/streets/:id` | `"Unnamed Road"` |
| Footpath Badge | `footpath_status` | `GET /api/v1/streets/:id` | `"Unknown"` |
| Accessibility | `accessibility_status`, `tactile_paving` | `GET /api/v1/streets/:id` | `"Not Mapped"` |
| Freshness | `last_updated_at`, `source_name` | `GET /api/v1/streets/:id` | `"OpenStreetMap"` |
| Active Issues | `reports[]` | `GET /api/v1/streets/:id` | `"No active reports"` |

## S-08: Issue Reporting Workflow (`/reports/new`)
- **Roles:** User (Authenticated)
- **Steps:** 1. Location Pin (GPS or map drag) -> 2. Category (7 enums) -> 3. Description (10–500 chars) + Photos (0–3, max 5MB) -> 4. Review & Duplicate Warning -> 5. Submit (`POST /api/v1/reports` + `POST /api/v1/reports/:id/media`).

## S-09: My Reports & Report Detail (`/reports`, `/reports/:id`)
- **Roles:** User (Owner only)
- **APIs:** `GET /api/v1/reports/mine`, `GET /api/v1/reports/:id`, `PATCH /api/v1/reports/:id`, `DELETE /api/v1/reports/:id`.
- **Behaviour:** Shows status timeline; allows edit/withdraw only when `status == 'pending'`.

## S-10: Profile & Account Settings (`/profile`, `/profile/edit`, `/profile/delete`)
- **Roles:** User
- **APIs:** `GET /api/v1/users/me`, `PATCH /api/v1/users/me`, `DELETE /api/v1/users/me`.
- **Behaviour:** Logout clears `flutter_secure_storage` and routes to `/explore` as Guest.
