# StreetLens — Architecture Decision Records (ADRs)

## ADR-001: Fastify over Express for Node.js Backend
- **Context:** Need a TypeScript REST API with strong validation, logging, and low overhead.
- **Decision:** Use Fastify with TypeBox/Zod and Pino.
- **Consequence:** Faster request handling and built-in schema validation; team must follow Fastify plugin patterns.

## ADR-002: Supabase Auth over Custom Node.js Auth
- **Context:** Implementing secure email verification, password reset, and token rotation from scratch slows MVP.
- **Decision:** Use Supabase Auth for identity; keep RBAC (`roles`, `user_roles`) in PostgreSQL.
- **Consequence:** Rapid, secure auth; backend must verify Supabase JWTs and never trust client metadata.

## ADR-003: Separate Lightweight Web Admin for Moderation
- **Context:** Moderators need to review queues, photos, and audit logs efficiently.
- **Decision:** Build `apps/admin` as a separate React+Vite SPA rather than embedding admin screens in the mobile app.
- **Consequence:** Cleaner mobile UX and smaller mobile binary; requires deploying a static SPA.

## ADR-004: `flutter_map` + OpenStreetMap Tiles for MVP
- **Context:** Need an affordable, Android-first map with custom polylines and markers.
- **Decision:** Use `flutter_map` with OSM/Carto tile providers.
- **Consequence:** Avoids Google Maps per-request billing in MVP; requires proper tile attribution.
