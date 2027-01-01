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
