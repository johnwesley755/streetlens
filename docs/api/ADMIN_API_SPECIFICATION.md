# StreetLens — Admin & Moderation API Specification

**Canonical Contract:** [openapi.yaml](openapi.yaml) (OpenAPI 3.0.3)  
**Auth Header:** `Authorization: Bearer <ACCESS_TOKEN>` (**RS256** Spring Boot Application JWT, `iss=streetlens-api`, `aud=streetlens-api`)  
**Authorization:** Spring Security enforces PostgreSQL `user_roles` (`moderator` or `admin`). Frontend route guards are UI convenience only. Every mutating action writes to `audit_logs`.

## 1. Moderation Endpoints (`moderator` or `admin`)
| ID | Method | Path | Query / Request Schema | Response Schema | Valid Source States | Status Codes |
|---|---|---|---|---|---|---|
| `MOD-01` | `GET` | `/api/v1/moderation/reports` | `?status=pending&page=0&size=20` (`status` non-draft only: `pending\|approved\|rejected\|flagged\|resolved\|expired\|withdrawn`; `page>=0`; `size 1..50`; `draft` reports are private and excluded) | `PaginatedModerationReportsResponse` | Non-draft only | `200`, `401`, `403` |
| `MOD-02` | `GET` | `/api/v1/moderation/reports/{id}` | Path `id` (uuid) | `ModerationReportResponse` (exclusive moderator/admin review endpoint; owners use `GET /reports/{id}`) | Any non-draft | `200`, `401`, `403` |
| `MOD-03` | `POST` | `/api/v1/moderation/reports/{id}/approve` | `ModerationActionRequest` (optional `comment`) | `ReportResponse` | `pending`, `flagged` | `200`, `401`, `403`, `409` |
| `MOD-04` | `POST` | `/api/v1/moderation/reports/{id}/reject` | `RejectReportRequest` (required `reason`, 5..300) | `ReportResponse` | `pending`, `flagged` | `200`, `400`, `401`, `403`, `409` |
| `MOD-05` | `POST` | `/api/v1/moderation/reports/{id}/flag` | `FlagReportRequest` (required `reason`, 5..300) | `ReportResponse` | `pending` | `200`, `400`, `401`, `403`, `409` |
| `MOD-06` | `POST` | `/api/v1/moderation/reports/{id}/resolve` | `ModerationActionRequest` (optional `comment`) | `ReportResponse` | `approved` | `200`, `401`, `403`, `409` |
| `MOD-07` | `POST` | `/api/v1/moderation/reports/{id}/expire` | `ModerationActionRequest` (optional `comment`) | `ReportResponse` | `approved` | `200`, `401`, `403`, `409` |

## 2. Administration Endpoints (`admin` only)
| ID | Method | Path | Query / Request Schema | Response Schema | Status Codes |
|---|---|---|---|---|---|
| `ADM-01` | `GET` | `/api/v1/admin/collection-runs` | `?page=0&size=20` (`page>=0`; `size 1..50`) | `PaginatedCollectionRunsResponse` | `200`, `401`, `403` |
| `ADM-02` | `GET` | `/api/v1/admin/data-quality` | `?areaSlug=<optional string>` | `DataQualityMetricsResponse[]` | `200`, `401`, `403` |
| `ADM-03` | `GET` | `/api/v1/admin/audit-logs` | `?page=0&size=50` (`page>=0`; `size 1..50`) | `PaginatedAuditLogsResponse` | `200`, `401`, `403` |
| `ADM-04` | `PATCH` | `/api/v1/admin/users/{id}/roles` | `UserRoleUpdateRequest` (`roles[]`) | `UserRolesResponse` | `200`, `401`, `403` |
| `ADM-05` | `GET` | `/api/v1/admin/users` | `?email=<optional>&page=0&size=20` (`page>=0`; `size 1..50`) | `PaginatedAdminUsersResponse` | `200`, `401`, `403` |
