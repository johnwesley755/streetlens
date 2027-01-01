# StreetLens — User Journeys

## Journey 1: First-Time Guest Explores OMR
1. User opens StreetLens -> Splash screen restores config & checks session (none found -> Guest mode).
2. Welcome screen introduces StreetLens -> User taps "Explore as Guest" (or skips).
3. Location permission explanation appears -> User either grants GPS or selects "Choose Area Manually" (e.g., Thoraipakkam).
4. Main Map / Explore loads OMR baseline data from OSM without requiring login.
5. User toggles "Footpaths" and "Obstructions" layers and taps a road segment to see its bottom sheet summary.

## Journey 2: User Searches for a Street & Views Details
1. User taps Search bar on Home/Explore.
2. Types "Perungudi" or "OMR Service Road" (300ms debounce).
3. Selects a street from Search Results.
4. Street Detail screen opens showing:
   - Footpath continuity & surface
   - Crossings & kerb/tactile info
   - Accessibility status (with honest "Unknown" / "Not Mapped" badges)
   - Data source ("OpenStreetMap") & last-updated timestamp
   - Active approved community obstruction reports.

## Journey 3: User Signs In (Firebase Google Sign-In or Email OTP)
1. Guest taps "Report Issue" or "Sign In" -> Prompted to authenticate.
2. **Option A (Google Sign-In):** User taps "Continue with Google" -> Flutter obtains Firebase ID token -> calls `POST /api/v1/auth/firebase-exchange` -> Spring Boot issues RS256 Access JWT + Refresh Token.
3. **Option B (Email OTP):** User enters email -> `POST /api/v1/auth/otp/request` -> enters 6-digit OTP -> `POST /api/v1/auth/otp/verify` -> Spring Boot issues RS256 Access JWT + Refresh Token.
4. Flutter stores tokens in `flutter_secure_storage` and calls `GET /api/v1/users/me`.

## Journey 4: Authenticated User Submits an Issue Report
1. Authenticated user taps "+ Report Issue" on Map or Street Detail.
2. Step 1: Confirm location (GPS or drag pin on map within OMR bounds).
3. Step 2: Select category (e.g., `waterlogging`).
4. Step 3: Enter description (min 10 chars, max 500 chars) and optionally attach 1–3 photos.
5. Backend checks for nearby duplicate reports (`pending`/`approved` within 50m & 24h) -> If found, shows Duplicate Warning (user can view existing or proceed).
6. User reviews summary and taps "Submit".
7. Report created with status `pending`; user navigated to Submission Success -> "My Reports".

## Journey 5: User Tracks Report Status
1. User opens "My Reports" tab.
2. Sees list of own reports with status badges (`Pending`, `Approved`, `Rejected`, `Resolved`, `Expired`).
3. Taps a report -> Views Report Detail, attached photos, and `report_status_history` timeline.
4. If `pending`, user may edit description/category or withdraw the report.

## Journey 6: Moderator Approves or Rejects a Report
1. Moderator logs into Web Admin (`apps/admin`).
2. Opens Moderation Queue (`status=pending`).
3. Selects a report -> Reviews location on mini-map, description, and photos.
4. Clicks "Approve" (or "Reject" with mandatory reason).
5. Backend records `moderation_actions`, updates `user_reports.status`, appends `report_status_history`, and writes `audit_logs`.
6. Approved report immediately appears on the public mobile map.

## Journey 7: User Logs Out & Session Cleared
1. User opens Profile -> Taps "Log Out" -> Confirms in dialog.
2. Flutter calls `POST /api/v1/auth/logout` (revoking refresh token family), clears `flutter_secure_storage`, signs out of Firebase, and routes to Explore/Map in Guest mode.
