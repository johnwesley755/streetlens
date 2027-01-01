# StreetLens — Admin & Moderation API Specification (Phase 2.2)

**Auth Header:** `Authorization: Bearer <ACCESS_TOKEN>` (Spring Boot Application JWT)  
**Authorization:** Spring Security enforces PostgreSQL `user_roles` (`moderator` or `admin`). Every mutating action writes to `audit_logs`.

## 1. Moderation Endpoints (`moderator` or `admin`)
| ID | Method | Path | Query / Body | Response | Status Codes |
|---|---|---|---|---|---|
| MOD-01 | `GET` | `/api/v1/moderation/reports` | `?status=pending&page=0&size=20` | `PaginatedModerationReportsResponse` | `200`, `401`, `403` |
| MOD-02 | `GET` | `/api/v1/moderation/reports/{id}` | Path `id` (uuid) | `ModerationReportResponse` | `200`, `401`, `403`, `404` |
| MOD-03 | `POST` | `/api/v1/moderation/reports/{id}/approve` | `{ "comment": "string?" }` | `ReportResponse` | `200`, `401`, `403`, `409` |
| MOD-04 | `POST` | `/api/v1/moderation/reports/{id}/reject` | `{ "reason": "string (required, 5..300)" }` | `ReportResponse` | `200`, `400`, `401`, `403`, `409` |
| MOD-05 | `POST` | `/api/v1/moderation/reports/{id}/flag` | `{ "reason": "string (required)" }` | `ReportResponse` | `200`, `400`, `401`, `403` |
| MOD-06 | `POST` | `/api/v1/moderation/reports/{id}/resolve` | `{ "comment": "string?" }` | `ReportResponse` | `200`, `401`, `403`, `409` |
| MOD-07 | `POST` | `/api/v1/moderation/reports/{id}/expire` | `{ "comment": "string?" }` | `ReportResponse` | `200`, `401`, `403`, `409` |

## 2. Administration Endpoints (`admin` only)
| ID | Method | Path | Query / Body | Response | Status Codes |
|---|---|---|---|---|---|
| ADM-01 | `GET` | `/api/v1/admin/collection-runs` | `?page=0&size=20` | `PaginatedCollectionRunsResponse` | `200`, `401`, `403` |
| ADM-02 | `GET` | `/api/v1/admin/data-quality` | `?areaSlug=string?` | `DataQualityMetricsResponse[]` | `200`, `401`, `403` |
| ADM-03 | `GET` | `/api/v1/admin/audit-logs` | `?page=0&size=50` | `PaginatedAuditLogsResponse` | `200`, `401`, `403` |
| ADM-04 | `PATCH` | `/api/v1/admin/users/{id}/roles` | `{ "roles": ["user", "moderator"] }` | `UserRolesResponse` | `200`, `400`, `401`, `403` |
