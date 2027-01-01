---
name: backend-api-development
description: Implement Fastify TypeScript REST endpoints with Zod/TypeBox validation, Supabase JWT verification, and RBAC.
---
# Skill: `backend-api-development`
- **Purpose:** Build `apps/backend` endpoints matching `docs/api/API_SPECIFICATION.md` and `docs/api/openapi.yaml`.
- **When to use:** Milestones M3, M4, M9, M10, M11, M12, M13.
- **Procedure:**
  1. Define request/response schema (Zod/TypeBox).
  2. Add `authenticateJwt` and `requireRole(...)` preHandlers for protected routes.
  3. Enforce ownership (`user_id = req.user.id`) on user-owned resources.
  4. Use parameterized SQL queries (`pg`) — never string-concatenate user input.
- **Validation:** `cd apps\backend; npm test`
