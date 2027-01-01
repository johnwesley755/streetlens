---
name: streetlens-jwt-security
description: Implement Spring Security JWT validation, refresh token rotation, RBAC, and BOLA/IDOR prevention.
---
# StreetLens JWT & Application Security Skill

- **Activation:** When configuring Spring Security, JWT issuance/validation, RBAC, or ownership checks.
- **Token Contract:**
  - Header: `Authorization: Bearer <ACCESS_TOKEN>` (RS256/ES256, 15m TTL, `iss=streetlens-api`, `aud=streetlens-mobile`).
  - Refresh Token: 256-bit random, stored as SHA-256 hash in PostgreSQL, rotated on use with reuse detection.
- **Authorization Rules:**
  1. Resolve `roles` (`user`, `moderator`, `admin`) from PostgreSQL `user_roles`, never from client claims.
  2. Enforce `user_id = principal.id` on all user-owned resources (`user_reports`, `report_media`).
  3. Return `401` for missing/invalid/expired tokens; `403` for insufficient role/ownership.
- **Related Skills:** `streetlens-security-privacy`, `streetlens-testing`.
