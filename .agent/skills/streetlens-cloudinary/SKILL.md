---
name: streetlens-cloudinary
description: Implement backend-signed Cloudinary media uploads for optional pedestrian issue photographs.
---
# StreetLens Cloudinary Media Storage Skill

- **Activation:** When implementing report photo upload, signature generation, or media deletion.
- **Architecture:** Backend-signed direct upload from Flutter to Cloudinary.
- **Rules:**
  1. Never embed `CLOUDINARY_API_SECRET` in Flutter.
  2. Spring Boot verifies report ownership (`user_id = principal.id`) and `draft` status before generating a signed upload signature (`POST /api/v1/reports/{id}/media/sign`).
  3. On `POST /api/v1/reports/{id}/media`, Spring Boot **independently verifies** the asset with Cloudinary using server-side credentials (never trusting client-supplied `secureUrl`, `mimeType`, `sizeBytes`, or `publicId`).
  4. Enforce configurable limits: `JPEG`, `PNG`, `WebP` only, max 5MB, max 3 images per report.
  5. Report submission (`POST /api/v1/reports/{id}/submit`) without photos must always succeed.
- **Related Skills:** `streetlens-security-privacy`, `streetlens-springboot-backend`.
