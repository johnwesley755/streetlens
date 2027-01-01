---
name: streetlens-admin-web
description: Build the React + Vite + TypeScript Web Admin SPA for StreetLens moderation and administration.
---
# StreetLens Web Admin Skill (`apps/admin`)

- **Activation:** When building or modifying `apps/admin` (Moderation Queue, Report Review, Collection Runs, Data Quality, Audit Logs, User Role Management).
- **Stack:** React, Vite, TypeScript.
- **Auth & Security:**
  1. Uses the exact same Spring Boot Application JWT (`Authorization: Bearer <ACCESS_TOKEN>`) as mobile.
  2. Never determine authorization from client-side state alone; Spring Security enforces `moderator` / `admin` roles from PostgreSQL `user_roles`.
- **Commands (PowerShell):** `cd apps\admin; npm run dev` | `cd apps\admin; npm test`
- **Related Skills:** `streetlens-api-contract`, `streetlens-jwt-security`.
