# StreetLens — Deployment & Operations

## 1. Recommended MVP Infrastructure
- **Database:** Neon PostgreSQL + PostGIS (`NEEDS VERIFICATION` on target Neon tier).
- **Backend API (`apps/backend`):** Java 21 + Spring Boot 3.x container (Fly.io / Render; pricing `NEEDS VERIFICATION`).
- **Media Storage:** Cloudinary (backend-signed direct uploads).
- **Web Admin (`apps/admin`):** React + Vite + TypeScript static SPA (Vercel / Cloudflare Pages).
- **Python Data Pipeline:** GitHub Actions scheduled cron or manual trigger.
- **Monitoring:** Sentry + Spring Boot structured JSON logs.

## 2. Backups & Migrations
- Flyway migrations (`V1__...`) are the single source of truth; `spring.jpa.hibernate.ddl-auto=validate`.
- Automated daily PostgreSQL backups enabled on Neon; quarterly restoration test.
