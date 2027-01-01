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

## Journey 3: User Signs Up & Verifies Email
1. Guest taps "Report Issue" or "Sign In" -> Prompted to authenticate.
2. User taps "Create Account" -> Enters email, password, display name.
3. Flutter calls Supabase Auth `signUp()`.
4. Email Verification Status screen instructs user to check inbox.
5. User clicks verification link -> Returns to app -> Session becomes active -> Backend `GET /api/v1/users/me` provisions `user_profiles` and default `user` role.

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
2. Flutter calls Supabase Auth `signOut()`, clears secure token storage and user-specific caches.
3. App navigates to Explore/Map in Guest mode.
