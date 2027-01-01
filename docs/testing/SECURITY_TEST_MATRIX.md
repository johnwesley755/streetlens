# StreetLens — Security Test Matrix

| Test ID | Scenario | Expected Result |
|---|---|---|
| SEC-01 | User A accesses User B's `pending` report | `403 Forbidden` |
| SEC-02 | Guest calls `POST /api/v1/reports` | `401 Unauthorized` |
| SEC-03 | User calls `POST /api/v1/moderation/reports/:id/approve` | `403 Forbidden` |
| SEC-04 | Moderator calls `PATCH /api/v1/admin/users/:id/roles` | `403 Forbidden` |
| SEC-05 | User sends `role: "admin"` in `PATCH /api/v1/users/me` | Ignored / `400 Bad Request` |
| SEC-06 | Expired or invalid JWT | `401 Unauthorized` |
| SEC-07 | Oversized file upload (> 5MB) or `.exe` renamed `.jpg` | `400` / `415 Unsupported Media Type` |
| SEC-08 | SQL injection payload in `GET /api/v1/streets/search?q=' OR 1=1--` | Parameterized query; safe `200` empty/normal result |
