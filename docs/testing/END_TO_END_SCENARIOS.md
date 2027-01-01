# StreetLens — End-to-End Test Scenarios

1. **E2E-01 (Guest Exploration):** Launch app -> Deny GPS -> Select Thoraipakkam -> Pan map -> Open Street Detail -> Verify `Unknown` badges & OSM source.
2. **E2E-02 (Auth Lifecycle):** Register -> Verify email -> Login -> `GET /api/v1/users/me` -> Logout -> Verify token cleared.
3. **E2E-03 (Report & Moderation):** User submits report with photo -> Appears in `My Reports` as `pending` -> Moderator approves in Web Admin -> Appears on public map.
4. **E2E-04 (Account Deletion):** User deletes account -> `401` on subsequent API calls with old token.
