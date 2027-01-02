# StreetLens — Security Test Matrix

| Test ID | Scenario | Expected Result |
|---|---|---|
| `SEC-01` | User A accesses, edits, deletes, signs media, submits, or withdraws User B's report | `403 Forbidden` |
| `SEC-02` | Guest calls `POST /api/v1/reports` or any protected endpoint | `401 Unauthorized` |
| `SEC-03` | Regular user calls `POST /api/v1/moderation/reports/{id}/approve` | `403 Forbidden` |
| `SEC-04` | Moderator calls `PATCH /api/v1/admin/users/{id}/roles` | `403 Forbidden` |
| `SEC-05` | User sends `role: "admin"` in `PATCH /api/v1/users/me` | Ignored or `400 Bad Request`; `user_roles` unchanged |
| `SEC-06` | Expired, malformed, wrong-audience, or non-RS256 (e.g., `HS256`/`ES256`/`none`) JWT | `401 Unauthorized` |
| `SEC-07` | Oversized photo (> 5 MB), disallowed MIME/magic-bytes (e.g., `.exe` renamed `.jpg`), or > 3 photos | `400` / `413` / `415` |
| `SEC-08` | SQL injection payload in `GET /api/v1/streets/search?q=' OR 1=1--` | Parameterized query; safe `200` |
| `SEC-09` | Email OTP brute-force (> 5 attempts), expired OTP, or resend within 60s cooldown | `400` / `429`; challenge locked; anti-enumeration `202` on request |
| `SEC-10` | Reuse of an already-rotated refresh token | Entire `family_id` revoked; `401 Unauthorized`; audit event logged |
| `SEC-11` | Client sends spoofed `cloudinaryPublicId` from another report's folder or unverified asset | Backend independent Cloudinary check rejects with `400`/`403` |
| `SEC-12` | Owner attempts `PATCH` or `DELETE` on a `pending` report, or `withdraw` on a `draft`/`approved` report | `409 Conflict` |
| `SEC-13` | Moderator attempts `approve` on a `withdrawn`/`rejected` report, or `reject`/`flag` without `reason` | `409 Conflict` / `400 Bad Request` |
| `SEC-14` | User A lists, marks read, or unregisters User B's notification or `device_registrations` row (or sends spoofed `userId`) | `403 Forbidden` (client `userId` ignored) |
| `SEC-15` | User B submits an FCM token currently active under User A (`POST /notifications/devices`) | `409 Conflict` (`DEVICE_TOKEN_CONFLICT`); no silent reassignment |
| `SEC-16` | FCM sends `UNREGISTERED` vs `INVALID_ARGUMENT` payload error; verify push payload contains zero OTP/JWT/email/private text | `UNREGISTERED` deactivates token & clears both `fcm_token_hash` and `fcm_token_encrypted`; `INVALID_ARGUMENT` preserves token & logs payload error |
| `SEC-17` | Brevo API key missing/redacted in logs, OTP absent from DB/outbox/logs, `202` anti-enumeration on provider timeout, pessimistic OTP quota headroom, ambiguous timeout retention, `duplicate_parameter` idempotency, lifecycle deferral without burning `attempts` | Zero secret/OTP leakage; `202` preserved; OTP priority enforced without concurrent oversubscription or double-counting |
| `SEC-18` | In-flight push/email worker runs after `DELETE /api/v1/users/me` soft-deletes profile or after `logout`/`logout-all` | Worker re-checks all 5 eligibility checks (`account_status == 'active'`, `push_enabled`, `is_active`, `permission_status == 'granted'`, matching `user_id`), skips delivery, hash & ciphertext NULL, `email_outbox.payload_json` NULL |
| `SEC-19` | Legitimate logout (`AUTH-06` w/ `deviceRegistrationId` or `AUTH-07` `logout-all`) followed by User B registering same FCM token; concurrent registration race | User A row revoked (`fcm_token_hash=NULL`, `fcm_token_encrypted=NULL`), pending deliveries skipped; User B creates new row with zero transferred history; concurrent duplicate resolves safely via partial unique index |
| `SEC-20` | Device has `push_enabled=true` but `permission_status='denied'` or `'unknown'` | Zero `notification_deliveries` rows created during fanout; PostgreSQL `S-11` history remains accessible |
| `SEC-21` | Concurrent `POST /notifications/devices` and background re-key job submit same FCM token using old (`v_prev`) and new (`v_curr`) HMAC key versions during rotation | `pg_advisory_xact_lock(DEVICE_REG_ROTATION_LOCK_ID)` + dual-version lookup serializes writes; zero duplicate active rows; caller row upgraded in place; cross-account collision returns `409 DEVICE_TOKEN_CONFLICT` |
| `SEC-22` | Offline logout fails network call; reconnect occurs; User B signs in; separately verify online logout with confirmed `204` + `deleteToken()` | Offline logout sets `pending_device_cleanup`, wipes tokens/cache, suppresses foreground display, never claims remote revocation, retries `deleteToken()` on reconnect and before User B registers; confirmed `204` + `deleteToken()` guarantees zero old-account pushes afterward |
