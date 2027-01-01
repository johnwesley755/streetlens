---
name: streetlens-admin-web
description: Design and build the React + Vite + TypeScript Web Admin SPA for StreetLens moderation and operations.
---
# StreetLens Web Admin Skill (`apps/admin`)

## Activation Conditions
Load when specifying or (after Phase 3 approval) building `apps/admin` (Login, Dashboard, Pending/Flagged Queues, Report Review, Media Preview, Collection Runs, Data Quality, Audit Logs, User Role Management).

## Purpose & Scope
Provide a lightweight, desktop-first static SPA for Moderators and Administrators, keeping admin workflows out of the mobile APK.

## Responsibilities
- Feature structure under `src/features/{auth,dashboard,moderation,admin-ops,users}` + `src/core/{api,auth,router,components}`.
- Consume the exact same Spring Boot REST API and RS256 Application JWT (`aud=streetlens-api`) as mobile.
- Implement every screen in `docs/ux/WEB_ADMIN_SCREEN_SPECIFICATIONS.md` with confirmation dialogs and clear error feedback.

## Required Files to Read
- `AGENTS.md`
- `docs/ux/WEB_ADMIN_SCREEN_SPECIFICATIONS.md`
- `docs/api/ADMIN_API_SPECIFICATION.md`
- `docs/api/openapi.yaml`

## Technology & Architecture Rules
- React, Vite, TypeScript. **Node.js/npm is permitted ONLY as frontend tooling for `apps/admin`, never as a backend runtime.**
- Frontend route guards and role toggles are **UI convenience only** — Spring Security enforces PostgreSQL `user_roles` on every request.
- Standardize API client with automatic `Authorization: Bearer <ACCESS_TOKEN>` header and single-flight refresh on `401`.

## Workflow
1. Read `WEB_ADMIN_SCREEN_SPECIFICATIONS.md` and `ADMIN_API_SPECIFICATION.md`.
2. Generate/align TypeScript types strictly with `docs/api/openapi.yaml`.
3. Build accessible forms/tables with loading skeletons, empty states, error retries, and `403`/`409` handling.
4. Add confirmation dialogs for Approve, Reject (mandatory `reason` 5–300 chars), Flag (mandatory `reason`), Resolve, Expire, and Role changes.
5. Run `cd apps\admin; npm test` (post-approval).

## Security & Privacy Constraints
- Zero backend secrets in Vite env vars (`VITE_*` variables are public in bundles).
- Never display reporter email, Firebase UID, or raw tokens in the moderation review UI (`reporterDisplayName` only).
- Handle `401` by clearing session and redirecting to `/login`; handle `403` with explicit access-denied state.

## Failure & Edge Cases
- `409 Conflict` when moderating a report that the owner concurrently withdrew (`RPT-09`) -> alert moderator and refresh queue.
- Moderator attempting `/admin/*` endpoints -> graceful `403` state (never leak admin data).

## Testing & Validation Requirements
- Post-approval: `cd apps\admin; npm run dev`, `cd apps\admin; npm test`, role-guard & form-validation tests.

## Completion Checklist
- [ ] Uses shared `aud=streetlens-api` RS256 Access JWT.
- [ ] Reject & Flag enforce mandatory `reason` (5–300 chars).
- [ ] `ModerationReportResponse` fields rendered without exposing private PII.
- [ ] `UserRolesResponse` used on role management screen.

## Related Skills
`streetlens-api-contract`, `streetlens-jwt-security`, `streetlens-security-privacy`, `streetlens-testing`.

## Prohibited Actions
- Never treat client-side role checks as a security boundary.
- Never build a Node.js/Express/Fastify backend inside `apps/admin`.
- Never create `apps/admin` source code before explicit Phase 3 approval.
