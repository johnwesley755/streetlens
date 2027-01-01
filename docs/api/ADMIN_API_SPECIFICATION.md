# StreetLens — Admin & Moderation API Specification

All endpoints require a valid Supabase JWT **and** backend-verified `moderator` or `admin` role. Every mutating action writes to `audit_logs`.

## 1. Moderation Endpoints (`moderator` or `admin`)
| ID | Method | Path | Purpose |
|---|---|---|---|
| MOD-01 | `GET` | `/api/v1/moderation/reports` | List reports by `status` (`pending`, `flagged`, `approved`, `rejected`) |
| MOD-02 | `GET` | `/api/v1/moderation/reports/:id` | Full report detail + media + reporter metadata |
| MOD-03 | `POST` | `/api/v1/moderation/reports/:id/approve` | Transition `pending`/`flagged` -> `approved` |
| MOD-04 | `POST` | `/api/v1/moderation/reports/:id/reject` | Transition -> `rejected` (requires `reason`) |
| MOD-05 | `POST` | `/api/v1/moderation/reports/:id/flag` | Transition -> `flagged` |
| MOD-06 | `POST` | `/api/v1/moderation/reports/:id/resolve` | Transition `approved` -> `resolved` |
| MOD-07 | `POST` | `/api/v1/moderation/reports/:id/expire` | Transition `approved` -> `expired` |

## 2. Administration Endpoints (`admin` only)
| ID | Method | Path | Purpose |
|---|---|---|---|
| ADM-01 | `GET` | `/api/v1/admin/collection-runs` | View Python pipeline run history & status |
| ADM-02 | `GET` | `/api/v1/admin/data-quality` | View coverage metrics per pilot area |
| ADM-03 | `GET` | `/api/v1/admin/audit-logs` | Paginated immutable audit log viewer |
| ADM-04 | `PATCH` | `/api/v1/admin/users/:id/roles` | Assign/revoke `user` or `moderator` role |
