---
name: streetlens-cloudinary
description: Implement backend-signed Cloudinary direct uploads with independent server-side asset verification for optional report photos.
---
# StreetLens Cloudinary Media Storage Skill

## Activation Conditions
Load when specifying or (after Phase 3 approval) building `POST /api/v1/reports/{id}/media/sign`, `POST /api/v1/reports/{id}/media`, Flutter photo uploads, or media cleanup/deletion.

## Purpose & Scope
Provide safe, optional photographic attachments (0–3 per report, <= 5 MB each, `JPEG`/`PNG`/`WebP`) without exposing `CLOUDINARY_API_SECRET` to clients or trusting client-provided metadata.

## Responsibilities
- Spring Boot generates time-limited signed upload parameters scoped to `folder = streetlens/reports/{reportId}` only after confirming ownership and `draft` status.
- Flutter uploads directly to Cloudinary and sends **only** `{ "cloudinaryPublicId": "..." }` to `POST /api/v1/reports/{id}/media`.
- Spring Boot **independently verifies** the asset with Cloudinary using server-side credentials before inserting `report_media`.

## Required Files to Read
- `AGENTS.md`
- `docs/api/openapi.yaml`
- `docs/architecture/DATA_FLOW_AND_INTEGRATION.md`
- `docs/architecture/SECURITY_ARCHITECTURE.md`

## Technology & Architecture Rules
- Backend-signed direct upload (never backend-proxied binary streaming for MVP).
- Report creation (`draft`) and submission (`RPT-08`) with zero photos must always succeed.
- Limits: max 3 photos per report, max 5,242,880 bytes (5 MB) each, allowed formats `image/jpeg`, `image/png`, `image/webp`.

## Workflow
1. Client creates `draft` report (`POST /api/v1/reports`).
2. Client requests signature (`POST /api/v1/reports/{id}/media/sign`); backend verifies owner + `draft` status + `< 3` existing attachments.
3. Client uploads image directly to Cloudinary using signed params.
4. Client confirms with `POST /api/v1/reports/{id}/media` sending **only** `cloudinaryPublicId`.
5. Backend fetches asset metadata directly from Cloudinary Admin API and checks: existence, folder prefix matches `streetlens/reports/{reportId}`, resource type `image`, format in allowlist, actual bytes `<= 5242880`, not already attached (`UNIQUE cloudinary_public_id`).
6. Backend stores server-verified `secure_url`, `mime_type`, and `size_bytes` in `report_media`.
7. On `draft` deletion (`DELETE /api/v1/reports/{id}`), enqueue asynchronous Cloudinary asset cleanup.

## Security & Privacy Constraints
- Never embed `CLOUDINARY_API_SECRET` in `apps/mobile` or `apps/admin`.
- Never trust client-supplied `secureUrl`, `mimeType`, or `sizeBytes`.
- Prevent cross-report asset theft by checking the asset's exact `folder` prefix matches `{reportId}`.

## Failure & Edge Cases
- Expired signature -> return clear retry prompt so Flutter requests a fresh signature without losing the `draft`.
- Partial failure (e.g., 1 of 2 photos fails) -> preserve draft and attached valid photo; allow retry or submit with 1 photo.
- Duplicate `cloudinaryPublicId` -> `409 Conflict`.
- Non-draft report sign/confirm attempt -> `409 Conflict`.

## Testing & Validation Requirements
- Test `SEC-07` (oversized / invalid format) and `SEC-11` (spoofed `cloudinaryPublicId` from another report folder).
- Test zero-photo report submission succeeds.

## Completion Checklist
- [ ] Only `cloudinaryPublicId` accepted on `POST /reports/{id}/media`.
- [ ] Server independently fetches & verifies asset from Cloudinary.
- [ ] Ownership and `draft`-only rules enforced.
- [ ] Zero Cloudinary secrets in clients.

## Related Skills
`streetlens-security-privacy`, `streetlens-springboot-backend`, `streetlens-flutter-mobile`, `streetlens-testing`.

## Prohibited Actions
- Never use Cloudinary for geographic datasets, map tiles, database records, or secrets.
- Never trust client-provided URLs, sizes, or MIME types.
