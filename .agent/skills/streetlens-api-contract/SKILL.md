---
name: streetlens-api-contract
description: Enforce OpenAPI 3.0.3 contract-first API development across Spring Boot, Flutter Dio, and React Web Admin clients.
---
# StreetLens API Contract & Integration Skill

## Activation Conditions
Load before adding, changing, or reviewing any REST endpoint, DTO schema, pagination model, error contract, or client API call.

## Purpose & Scope
Keep `docs/api/openapi.yaml` as the single canonical API contract synchronized 1:1 with `API_SPECIFICATION.md`, `ADMIN_API_SPECIFICATION.md`, mobile UX (`S-01`..`S-12`), and web admin UX.

## Responsibilities
- Ensure every operation has unique `operationId`, `summary`, `description`, `tags`, `security`/`x-required-roles` (where protected), typed request/response schemas, and accurate `2xx`/`4xx` status codes.
- Maintain typed pagination models (`PaginatedStreetsResponse`, `PaginatedReportsResponse`, `PaginatedModerationReportsResponse`, `PaginatedCollectionRunsResponse`, `PaginatedAuditLogsResponse`, `PaginatedNotificationsResponse`, `PaginatedAdminUsersResponse`).
- Maintain strict GeoJSON (`GeoJsonPosition`, `GeoJsonPoint`, `GeoJsonLineString`, `GeoJsonPolygon`, `GeoJsonFeature`, `GeoJsonFeatureCollection`).

## Required Files to Read
- `AGENTS.md`
- `docs/api/openapi.yaml`
- `docs/api/API_SPECIFICATION.md`
- `docs/api/ADMIN_API_SPECIFICATION.md`

## Technology & Architecture Rules
- Versioned prefix `/api/v1`; `camelCase` JSON fields; ISO-8601 UTC timestamps; WGS84 (`lat`, `lon`).
- Standard error envelope: `{ "error": { "code", "message", "details" } }`.
- `204 No Content` responses must never declare response bodies.
- Draft `DELETE /reports/{id}` description must say `Draft deleted`, never `Withdrawn`.

## Workflow
1. Update `docs/api/openapi.yaml` first.
2. Update `API_SPECIFICATION.md` and/or `ADMIN_API_SPECIFICATION.md` to match 1:1.
3. Update affected mobile/admin screen specs and `REQUIREMENT_TRACEABILITY_MATRIX.md`.
4. Run `python -m pip install -r tools/documentation-validation/requirements.txt`, then `python tools/documentation-validation/validate_docs.py` and `python -m unittest discover -s tools/documentation-validation -v`.

## Security & Privacy Constraints
- Every protected operation must declare `security: [{ bearerAuth: [] }]`, `x-required-roles`, `401`, and `403`.
- Public endpoints must never accidentally inherit bearer security.
- Never expose internal hashes, tokens, or unnecessary reporter PII in response DTOs.

## Failure & Edge Cases
- Reject generic untyped `{ type: object }` pagination/GeoJSON placeholders.
- Distinguish `400` (validation), `401` (auth), `403` (RBAC/ownership), `404` (not found), `409` (invalid state transition / duplicate), and `429` (rate limit / cooldown).

## Testing & Validation Requirements
- Documentation phase: OpenAPI YAML parse, `$ref` resolution, parity checks in `validate_docs.py`.
- Post-approval: contract tests against `springdoc-openapi` generated spec.

## Completion Checklist
- [ ] All `$ref` references resolve cleanly.
- [ ] Markdown API specs match `openapi.yaml` 1:1.
- [ ] `StreetDetailResponse` matches `S-07` (`approvedReports[]`, `wheelchairAccess`, `sourceModifiedAt`, `retrievedAt`, nullable `observedAt`, `freshnessState`).
- [ ] Owner `GET /reports/{id}` is strictly owner-only (`x-owner-only: true`) and returns `ReportDetailResponse`; moderators/admins exclusively use `GET /moderation/reports/{id}` (`ModerationReportResponse`).
- [ ] `POST /auth/firebase-exchange` documents `409 Conflict` (`ACCOUNT_EMAIL_CONFLICT`).
- [ ] `FlagReportRequest` used on `/flag`, `RejectReportRequest` on `/reject`, `UserRolesResponse` on `/admin/users/{id}/roles`.
- [ ] Notification & preference endpoints (`NTF-01`..`NTF-08`) enforce `x-owner-only: true`, never accept client `userId`, never return raw `fcmToken`, and document `409 DEVICE_TOKEN_CONFLICT`.

## Related Skills
`streetlens-springboot-backend`, `streetlens-flutter-mobile`, `streetlens-admin-web`, `streetlens-documentation-orchestrator`.

## Prohibited Actions
- Never consume an undocumented endpoint from Flutter or Web Admin.
- Never leave contradictory response names between Markdown and OpenAPI.
