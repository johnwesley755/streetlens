# StreetLens — Deployment & Operations

## 1. Recommended MVP Infrastructure
- **Database + Auth + Object Storage:** Supabase (Managed PostgreSQL + PostGIS + Auth + Storage). *Note: Current free-tier/Pro limits `NEEDS VERIFICATION` at supabase.com/pricing.*
- **Backend API (`apps/backend`):** Fly.io or Render (Node.js 22 container). *Pricing/limits `NEEDS VERIFICATION`.*
- **Web Admin (`apps/admin`):** Vercel or Cloudflare Pages (static SPA).
- **Python Data Pipeline:** GitHub Actions scheduled cron (weekly) or manual trigger.
- **Error Monitoring & Logs:** Sentry (free tier) + Fastify Pino structured JSON logs.

## 2. Backups & Migrations
- Database migrations managed via versioned SQL files in `database/migrations/` (forward-only with tested rollback scripts).
- Automated daily PostgreSQL backups enabled on managed host; quarterly restoration test.
