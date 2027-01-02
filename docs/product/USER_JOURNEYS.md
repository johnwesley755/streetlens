# StreetLens — User Journeys

All API calls in these journeys match `docs/api/openapi.yaml`.

## Journey 1: First-Time Guest Explores OMR (No Login, No GPS)
1. User opens StreetLens (`S-01`) -> `GET /api/v1/config`, checks `flutter_secure_storage` (no tokens -> Guest mode).
2. Welcome screen (`S-02`) introduces StreetLens -> user taps "Continue as Guest".
3. Location permission explanation appears -> user denies GPS and selects "Choose Area Manually" (e.g., Thoraipakkam).
4. Explore (`S-04`) calls `GET /api/v1/areas`, `GET /api/v1/areas/thoraipakkam`, and `GET /api/v1/areas/thoraipakkam/streets?page=0&size=20&sort=name,asc` (`GEO-08`).
5. User switches to Map (`S-06`), toggles layers, and taps a feature to preview its summary.

## Journey 2: User Searches for a Street & Views Details
1. User opens Search (`S-05`) and types "Perungudi" or "OMR Service Road" (300ms debounce).
2. App calls `GET /api/v1/streets/search?q=...&page=0&size=20&sort=name,asc`.
3. User selects a street -> Street Detail (`S-07`) calls `GET /api/v1/streets/{id}` and displays:
   - Road and pedestrian segments (per-segment evidence status, no misleading averages)
   - Crossings, kerb, and tactile paving
   - Evidence badges (`present`, `absent`, `unknown`, `not_mapped`, `conflicting`) separate from freshness (`current`, `aging`, `stale`, `unknown`)
   - Source attribution (`OpenStreetMap contributors`) & observation timestamp
   - `approvedReports[]` (only `approved` community reports).

## Journey 3: User Signs In (Firebase Google Sign-In or Backend Email OTP)
1. Guest taps "Report Issue" or "Sign In" -> routed to `/auth/login` (`S-03`).
2. **Option A (Google Sign-In):** Flutter obtains a Firebase ID token via `firebase_auth` + `google_sign_in` -> sends it once to `POST /api/v1/auth/firebase-exchange` -> Spring Boot verifies via Firebase Admin SDK and returns RS256 Access JWT + opaque Refresh Token. If that email already belongs to an Email OTP account, backend returns `409 Conflict` (`ACCOUNT_EMAIL_CONFLICT`) with no silent merging and prompts Email OTP sign-in.
3. **Option B (Email OTP — Registration & Login):** User enters email (and optional `displayName`) -> `POST /api/v1/auth/otp/request` (`202 Accepted` anti-enumeration) -> enters 6-digit OTP -> `POST /api/v1/auth/otp/verify` -> Spring Boot verifies HMAC-SHA-256 hash and returns RS256 Access JWT + opaque Refresh Token.
4. Flutter stores tokens in `flutter_secure_storage` and calls `GET /api/v1/users/me`.

## Journey 4: Authenticated User Submits a Draft-First Issue Report
1. Authenticated user taps "+ Report Issue" on Map (`S-06`) or Street Detail (`S-07`) -> opens `S-08` (`/reports/new`).
2. User selects location (GPS or map pin drag inside OMR pilot bounds).
3. User selects one of the 7 issue categories (e.g., `waterlogging`).
4. User enters description (10–500 chars).
5. Flutter calls `POST /api/v1/reports` -> backend checks 50m/24h duplicates and creates the report with status **`draft`** (not visible to moderation), returning `id`.
6. *(Optional, 0–3 photos)* For each photo:
   - Flutter requests signed upload parameters via `POST /api/v1/reports/{id}/media/sign`.
   - Flutter uploads the image directly to Cloudinary.
   - Flutter calls `POST /api/v1/reports/{id}/media` sending **only** `{ "cloudinaryPublicId": "..." }`.
   - Spring Boot independently fetches and verifies the asset with Cloudinary server-side credentials (folder, existence, `JPEG/PNG/WebP`, <= 5 MB, <= 3 photos, no duplicates).
7. User reviews the draft summary (and can still edit via `PATCH /api/v1/reports/{id}` or discard via `DELETE /api/v1/reports/{id}`).
8. User taps "Submit Report" -> Flutter calls `POST /api/v1/reports/{id}/submit` (`RPT-08`).
9. Backend atomically transitions `draft` -> `pending`, appends `report_status_history`, and makes the report visible to moderation.
10. User sees Submission Confirmation and is navigated to "My Reports" (`S-09`).

## Journey 5: User Tracks, Edits Draft, or Withdraws Pending Report
1. User opens "My Reports" (`S-09`, `GET /api/v1/reports/mine`).
2. Sees own reports with status badges (`draft`, `pending`, `approved`, `rejected`, `flagged`, `resolved`, `expired`, `withdrawn`).
3. User taps a report -> calls `GET /api/v1/reports/{id}` (`ReportDetailResponse`) to view details, verified `media[]`, and `statusHistory[]` (no moderator-only fields).
4. **If `draft`:** User may edit (`PATCH /api/v1/reports/{id}`), attach/confirm photos, submit (`POST /api/v1/reports/{id}/submit`), or delete (`DELETE /api/v1/reports/{id}` -> `204 Draft deleted`).
5. **If `pending`:** Editing and draft deletion are **disabled/prohibited** (`409 Conflict` if attempted). User may explicitly withdraw the report via `POST /api/v1/reports/{id}/withdraw` (`RPT-09`), which transitions `pending` -> `withdrawn` and records `report_status_history`.
6. **If `approved`, `rejected`, `resolved`, `expired`, or `withdrawn`:** Report is read-only; status and history remain visible to the owner.

## Journey 6: Moderator Reviews a Report in Web Admin
1. Moderator signs in via `/login` using Firebase Google Sign-In or Email OTP -> receives RS256 Access JWT.
2. Opens Pending Queue (`GET /api/v1/moderation/reports?status=pending`).
3. Opens Report Review (`/reports/:id`, `GET /api/v1/moderation/reports/{id}`) to inspect location, description, media previews, reporter display name, and status history.
4. Executes an action: Approve (`MOD-03`), Reject with mandatory reason (`MOD-04`), Flag with mandatory reason (`MOD-05`), Resolve (`MOD-06`), or Expire (`MOD-07`).
5. Backend verifies role from PostgreSQL `user_roles`, validates transition, updates `user_reports.status`, inserts `moderation_actions`, appends `report_status_history`, and writes `audit_logs`.
6. Only `approved` reports appear publicly on `GET /api/v1/map/geojson` and `GET /api/v1/streets/{id}`.

## Journey 7: User Logs Out or Deletes Account
1. **Logout:** User taps "Log Out" in Profile (`S-10`) -> confirms -> Flutter calls `POST /api/v1/auth/logout` with `{ refreshToken, deviceRegistrationId }` (atomically revoking current refresh token family + owned device registration, clearing `fcm_token_hash`/`fcm_token_encrypted`, skipping pending deliveries), invokes `FirebaseMessaging.instance.deleteToken()` after `204` confirmation (or persists non-secret `pending_device_cleanup` marker if offline; never claims remote revocation without `204`, and makes no absolute zero-push claim for in-flight or FCM-accepted messages), clears `flutter_secure_storage` and local notification cache, signs out of Firebase, and routes to `/explore` in Guest mode.
2. **Account Deletion:** User taps "Delete Account" -> confirms -> Flutter calls `DELETE /api/v1/users/me` -> backend soft-deletes/anonymizes `user_profiles`, revokes all refresh tokens, explicitly revokes/clears `device_registrations`, resets `notification_preferences`, deletes `notifications`, scrubs `email_outbox.payload_json` and cancels pending jobs (`skipped`), writes `audit_logs`, and deletes Firebase identity **after commit** -> Flutter clears storage and routes to `/explore`.

## Journey 8: User Receives Report Updates & Manages Notification Preferences
1. After signing in (or submitting a first report), an authenticated user may opt into push notifications on `S-12` (`/profile/notifications`) -> app requests contextual Android 13+/iOS notification permission -> registers token via `POST /api/v1/notifications/devices` and enables `pushEnabled` via `PATCH /api/v1/users/me/notification-preferences`. Guests never see login or notification permission prompts.
2. Report status transitions (`RPT-08`, `MOD-03`..`MOD-07`) atomically create persistent `notifications` rows (owner `RPT-09` withdrawal does not).
3. User taps bell badge on `S-04`/`S-09` -> opens `S-11` (`/notifications`, `GET /api/v1/notifications`), reads/marks one (`PATCH /api/v1/notifications/{id}/read`) or all (`POST /api/v1/notifications/read-all`), and taps an entry to deep-link to `/reports/:id`.
4. If permission is denied or FCM is unavailable, in-app notification history continues working normally; `S-12` provides an OS Settings shortcut.
5. Opt-in `emailReportsEnabled` triggers Brevo lifecycle emails via `email_outbox`; mandatory OTP/security emails are unaffected by preferences.
