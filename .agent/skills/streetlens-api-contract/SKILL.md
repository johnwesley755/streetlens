---
name: streetlens-api-contract
description: Enforce contract-first API development between Spring Boot, OpenAPI, and Flutter Dio clients.
---
# StreetLens API Contract & Integration Skill

- **Activation:** Before adding or modifying any REST endpoint or Flutter API call.
- **Mandatory Rules:**
  1. No Flutter screen may consume an endpoint missing from `docs/api/API_SPECIFICATION.md` and `docs/api/openapi.yaml`.
  2. No backend response may include undocumented fields.
  3. Use `camelCase` JSON fields, ISO-8601 UTC timestamps, and WGS84 (`lat`, `lon`) coordinates.
  4. Standardize pagination (`page`, `size`, `totalElements`) and error JSON (`{ "error": { "code", "message", "details" } }`).
- **Related Skills:** `streetlens-springboot-backend`, `streetlens-flutter-mobile`.
