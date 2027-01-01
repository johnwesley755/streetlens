# StreetLens — Web Admin Screen Specifications (`apps/admin`)

**Stack:** React + Vite + TypeScript  
**Auth:** Same Spring Boot Application JWT (`Authorization: Bearer <ACCESS_TOKEN>`); backend `user_roles` (`moderator` or `admin`) is the sole authorization authority.

| Screen | Route | Role | Key APIs | States |
|---|---|---|---|---|
| Admin Login | `/login` | Public | `POST /api/v1/auth/firebase-exchange`, `POST /api/v1/auth/otp/request`, `POST /api/v1/auth/otp/verify` | Loading, Error (`401`/`403` if not mod/admin) |
| Moderator Dashboard | `/` | Moderator, Admin | `GET /api/v1/moderation/reports?status=pending` | Loading, Empty, Error |
| Pending & Flagged Queue | `/queue` | Moderator, Admin | `GET /api/v1/moderation/reports` | Loading, Empty, Error |
| Report Review & Media Preview | `/reports/:id` | Moderator, Admin | `GET /api/v1/moderation/reports/{id}`, `POST .../approve`, `.../reject`, `.../flag`, `.../resolve`, `.../expire` | Loading, Error, `409` Conflict |
| Collection Runs | `/admin/collection-runs` | Admin | `GET /api/v1/admin/collection-runs` | Loading, Empty, Error |
| Data Quality Metrics | `/admin/data-quality` | Admin | `GET /api/v1/admin/data-quality` | Loading, Empty, Error |
| Audit Logs | `/admin/audit-logs` | Admin | `GET /api/v1/admin/audit-logs` | Loading, Empty, Error |
| User Role Management | `/admin/users` | Admin | `PATCH /api/v1/admin/users/{id}/roles` | Loading, Validation, `403` |
