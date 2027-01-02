# StreetLens — Mobile Screen-by-Screen Specifications (`S-01`..`S-12`)

**Stack:** Flutter, Dart, Material 3, Riverpod, GoRouter, Dio (central `AuthInterceptor`), `flutter_map`, `flutter_secure_storage`, Firebase Auth (Google Sign-In).

---

## S-01: Splash & Initialisation (`/splash`)
- **Purpose / Role:** Bootstrap config and silently restore session (All roles).
- **Entry / Exit:** App launch -> `/welcome` (first launch) or `/explore`.
- **API:** `GET /api/v1/config` (`SYS-03`); if refresh token exists in `flutter_secure_storage`, call `POST /api/v1/auth/refresh` (`AUTH-05`).
- **Components & Actions:** Brand mark, progress indicator (auto-navigates).
- **States:** Loading (spinner); Offline/Error (falls back to cached config, routes to `/explore` with offline banner).
- **Acceptance Criteria:** Never blocks Guest entry if backend is unreachable.

## S-02: Welcome & Location Permission (`/welcome`, `/permissions/location`)
- **Purpose / Role:** Introduce OMR pilot and optional GPS permission (Guest).
- **Entry / Exit:** First launch from `/splash` -> `/explore`.
- **Components & Actions:** Product intro, "Continue as Guest", "Allow Location" (optional), "Choose Area Manually" (5 OMR areas).
- **Permission-Denied:** Never blocks exploration; routes to `/explore` with manual area selector highlighted.
- **Acceptance Criteria:** Guest reaches `/explore` with zero login and zero GPS.

## S-03: Authentication (`/auth/login`, `/auth/register`, `/auth/otp-verify`)
- **Purpose / Role:** Sign in via Firebase Google Sign-In or backend Email OTP (Guest).
- **Entry / Exit:** From Profile, My Reports, or `+ Report Issue` -> returns to `redirect` route.
- **APIs:**
  - Google: `firebase_auth` + `google_sign_in` -> `POST /api/v1/auth/firebase-exchange` (`AUTH-04`) -> `{ accessToken, refreshToken, expiresInSeconds }`.
  - Email OTP: `POST /api/v1/auth/otp/request` (`AUTH-01`, `202`), `POST /api/v1/auth/otp/resend` (`AUTH-03`, 60s cooldown), `POST /api/v1/auth/otp/verify` (`AUTH-02`).
  - Post-auth: `GET /api/v1/users/me` (`USR-01`).
- **Validation:** Valid email format; `displayName` 2–80 chars; OTP exactly 6 digits (`^[0-9]{6}$`).
- **States:** Loading, Invalid OTP (`400`), Rate limit/cooldown (`429`), Network error, Success.
- **Acceptance Criteria:** Tokens saved solely in `flutter_secure_storage`; zero secrets embedded.

## S-04: Home / Explore (`/explore`)
- **Purpose / Role:** Guest-first pilot area overview and street list (Guest, User).
- **Entry / Exit:** Bottom nav tab 1 -> `/search`, `/map`, `/streets/:id`.
- **APIs:** `GET /api/v1/areas` (`GEO-01`), `GET /api/v1/areas/{slug}` (`GEO-02`), `GET /api/v1/areas/{slug}/streets?page=0&size=20&sort=name,asc` (`GEO-08`, **no GPS required**).
- **Data Mapping:**

| Component | API Field | Endpoint | DB Source | Fallback |
|---|---|---|---|---|
| Area Chips | `name`, `slug` | `GET /api/v1/areas` | `pilot_areas` | Cached 5 OMR areas |
| Coverage Card | `mappedFootpathPercentage` | `GET /api/v1/areas/{slug}` | `data_quality_metrics` | `"Data pending"` |
| Area Streets List | `name`, `highwayType` | `GET /api/v1/areas/{slug}/streets` | `roads` | `"No mapped streets yet"` |

- **States:** Loading (skeleton), Empty, Error (retry), Offline (cached banner).
- **Acceptance Criteria:** Selecting any of the 5 OMR areas loads paginated streets without login or GPS.

## S-05: Search (`/search`)
- **Purpose / Role:** Debounced street search within OMR pilot (Guest, User).
- **API:** `GET /api/v1/streets/search?q=&areaSlug=` (`GEO-03`, 300ms debounce, min 2 chars).
- **Components & States:** Search input, area filter chips, local recent searches (max 10), results list (`PaginatedStreetsResponse`), Loading, Empty (`"No streets found in OMR pilot"`), Error, Offline.

## S-06: Interactive Map (`/map`)
- **Purpose / Role:** Map-centric layer exploration (Guest, User).
- **API:** `GET /api/v1/map/geojson?bbox=&layers=` (`GEO-07`, returns `GeoJsonFeatureCollection`).
- **Layers:** Footpaths (ON), Crossings (ON), Obstructions (`approved` only, ON), Accessibility (OFF).
- **Components & Actions:** `flutter_map` canvas with `"© OpenStreetMap contributors"`, layer toggle sheet, legend, tap bottom sheet ("View Street Details" -> `/streets/:id`, "+ Report Issue" -> `/reports/new`).
- **States:** Loading indicator, Empty ("No mapped data in view"), Offline banner, Error retry.

## S-07: Street Detail (`/streets/:id`)
- **Purpose / Role:** Detailed pedestrian infrastructure, provenance, freshness, and approved reports (Guest, User).
- **API:** `GET /api/v1/streets/{id}` (`GEO-05`, returns `StreetDetailResponse`).
- **Data Mapping (1:1 with `StreetDetailResponse`):**

| Component | API Field | DB Source | Fallback / Rule |
|---|---|---|---|
| Header | `name`, `pilotAreaName` | `roads`, `pilot_areas` | `"Unnamed Road"` |
| Footpath Evidence | `footpathStatus` | `road_segments` | `"unknown"` (never `"absent"`) |
| Accessibility | `accessibilityStatus`, `wheelchairAccess`, `tactilePaving` | `road_segments`, `pedestrian_segments` | `"not_mapped"` / `"unknown"` (`limited` shown as limited, never `"conflicting"`) |
| Segments & Crossings | `segments[]`, `crossings[]` | `road_segments`, `crossings` | Per-segment badges |
| Freshness & Source | `sourceName`, `sourceModifiedAt`, `retrievedAt`, `observedAt` (nullable), `freshnessState` | `infrastructure_observations`, `data_sources` | `"OpenStreetMap contributors"`; `observedAt == null` -> `"unknown"` (never label `sourceModifiedAt` as field verification) |
| Active Issues | `approvedReports[]` | `user_reports` (`status='approved'`) | `"No active reports"` |

- **States:** Loading, Empty (`approvedReports`), Error (`404`/network), Offline (cached with stale indicator).
- **Acceptance Criteria:** Evidence status and freshness are visually separate; never guarantees wheelchair accessibility.

## S-08: Issue Reporting Workflow (`/reports/new`)
- **Purpose / Role:** Draft-first multi-step issue reporting (Authenticated User).
- **Entry / Exit:** From Map/Street Detail (redirects Guest to `/auth/login?redirect=/reports/new`) -> on submit routes to `/reports`.
- **Exact Sequence & APIs:**
  1. Location pin (GPS or map drag inside OMR bounds).
  2. Category (7 enums) & description (10–500 chars).
  3. **Create Draft:** `POST /api/v1/reports` (`RPT-01`) -> creates `status: draft`, returns `id` (checks 50m/24h duplicates).
  4. **Optional Photos (0–3, JPEG/PNG/WebP, <= 5 MB):** `POST /api/v1/reports/{id}/media/sign` (`RPT-06`) -> direct upload to Cloudinary -> `POST /api/v1/reports/{id}/media` (`RPT-07`) sending **only** `{ "cloudinaryPublicId": "..." }` (Spring Boot verifies independently). Retry per photo on failure; partial upload failure never loses the draft.
  5. **Review Draft:** Owner may still edit (`PATCH /api/v1/reports/{id}`) or discard (`DELETE /api/v1/reports/{id}`).
  6. **Explicit Submit:** `POST /api/v1/reports/{id}/submit` (`RPT-08`) -> atomically transitions `draft` -> `pending`.
- **States:** Validation, Uploading progress, Duplicate warning, Offline (submit disabled; draft preserved), Error retry, Success confirmation.
- **Acceptance Criteria:** Zero-photo submission succeeds; `POST /reports` is never treated as final submission.

## S-09: My Reports & Report Detail (`/reports`, `/reports/:id`)
- **Purpose / Role:** View own reports, edit/delete drafts, explicitly withdraw pending reports (Authenticated Owner).
- **APIs:**
  - `GET /api/v1/reports/mine` (`RPT-02`, `PaginatedReportsResponse`)
  - `GET /api/v1/reports/{id}` (`RPT-03`, returns owner-facing `ReportDetailResponse` with `media[]` and `statusHistory[]`, no moderator-only fields)
  - `PATCH /api/v1/reports/{id}` (`RPT-04`, **`draft` only**)
  - `DELETE /api/v1/reports/{id}` (`RPT-05`, **`draft` only** -> `204 Draft deleted`)
  - `POST /api/v1/reports/{id}/withdraw` (`RPT-09`, **`pending` only** -> `withdrawn`)
- **Rules:** Pending reports **cannot** be edited or deleted as drafts (`409 Conflict`). Show confirmation dialog before draft delete or pending withdrawal. Status badges cover all 8 states (`draft`, `pending`, `approved`, `rejected`, `flagged`, `resolved`, `expired`, `withdrawn`).
- **States:** Loading, Empty, Error, Offline (cached list with stale banner), `403`/`409` handling.

## S-10: Profile & Account Settings (`/profile`, `/profile/edit`, `/profile/delete`)
- **Purpose / Role:** Manage display name, preferred area, logout, or delete account (Authenticated User).
- **APIs:** `GET /api/v1/users/me` (`USR-01`), `PATCH /api/v1/users/me` (`USR-02`), `DELETE /api/v1/users/me` (`USR-03`), `POST /api/v1/auth/logout` (`AUTH-06`), `POST /api/v1/auth/logout-all` (`AUTH-07`).
- **States:** Loading, Validation, Confirmation dialog (Logout & Delete Account), Error, Offline.
- **Acceptance Criteria:** Single-device Logout calls `POST /api/v1/auth/logout` with `{ refreshToken, deviceRegistrationId }` (atomically revoking refresh family + device registration + clearing hash/ciphertext + skipping pending deliveries), then (after `204`) calls `FirebaseMessaging.instance.deleteToken()` (wrapped in `try/catch`; requires network), clears `flutter_secure_storage`, cached `deviceRegistrationId`, and local notification cache, signs out Firebase, and routes to `/explore`. No absolute zero-push guarantee is claimed because already-in-flight external FCM requests and already-accepted FCM messages cannot be recalled (future attempts never intentionally use the revoked registration). On **offline/failed logout**, never claim remote revocation succeeded: persist a non-secret `pending_device_cleanup` marker (`{ deviceRegistrationId, needsFcmTokenDelete: true, createdAt }`), wipe auth tokens and local notification cache immediately, suppress foreground local notification display while signed out/pending cleanup, retry `deleteToken()` on reconnect, and run `deleteToken()` + fresh `getToken()` before any new account registers (stale server collisions still return `409 DEVICE_TOKEN_CONFLICT`; user can also run `logout-all` from another online device). `logout-all` revokes all refresh families and all active devices (preserving `notification_preferences`). Link to Notification Settings (`S-12` `/profile/notifications`).

## S-11: Notifications Centre (`/notifications`)
- **Purpose / Role:** Persistent PostgreSQL-backed in-app notification history and unread badge target (Authenticated User; bell icon on `S-04`/`S-09` hidden for Guests).
- **APIs:** `GET /api/v1/notifications?page=0&size=20&unreadOnly=false` (`NTF-03`), `GET /api/v1/notifications/unread-count` (`NTF-04`), `PATCH /api/v1/notifications/{id}/read` (`NTF-05`), `POST /api/v1/notifications/read-all` (`NTF-06`).
- **Components & Actions:** Paginated/lazy list, distinct unread (bold + `#0D6EFD` dot) vs read visual states, pull-to-refresh, `"Mark all read"`, tap marks read and deep-links to `/reports/:id` via auth guard.
- **Push Tap & Display Contract:** Notification + minimal data payload (`notificationId`, `eventType`, `reportId`) for system-managed background/terminated display (zero duplicate local display); foreground `onMessage` displays one local notification (`flutter_local_notifications`) and refreshes badge; `getInitialMessage()` / `onMessageOpenedApp` route to `/reports/:id`.
- **States:** Loading (skeleton), Empty (`"No notifications yet"`), Error (retry), Offline (cached read-only + stale banner).
- **Acceptance Criteria:** Fully usable when FCM is denied or unavailable; local notification cache wiped on logout/account switch.

## S-12: Notification Settings (`/profile/notifications`)
- **Purpose / Role:** Manage explicit opt-in push and report lifecycle email preferences (Authenticated User).
- **APIs:** `GET /api/v1/users/me/notification-preferences` (`NTF-07`), `PATCH /api/v1/users/me/notification-preferences` (`NTF-08`), `POST /api/v1/notifications/devices` (`NTF-01`), `DELETE /api/v1/notifications/devices/{id}` (`NTF-02`).
- **Components & Rules:** Toggle for **Push Notifications** (default `false`; triggers contextual Android 13+ `POST_NOTIFICATIONS` / iOS APNs permission **only** when toggled ON — never on first launch or Guest mode), toggle for **Report Status Emails** (default `false`), static notice explaining mandatory OTP/security emails cannot be disabled. On app resume, prompt response, and `onTokenRefresh`, Flutter checks OS permission and calls `POST /api/v1/notifications/devices` (`NTF-01`) to sync `permissionStatus` (`granted | denied | unknown`). If revoked in OS Settings after opt-in, `permission_status` becomes `denied` (cancelling pending deliveries for this device and excluding it from future fanout without toggling off account-level `pushEnabled`). In-app `S-11` history remains accessible regardless of OS permission.
- **States:** Permission-denied card with link to OS App Settings, Loading, Error retry, Offline notice, `409 DEVICE_TOKEN_CONFLICT` prompt instructing prior account sign-out/detach.
