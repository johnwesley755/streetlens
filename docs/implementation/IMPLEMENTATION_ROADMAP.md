# StreetLens — Implementation Roadmap

| Milestone | Goal | Key Deliverables | Validation |
|---|---|---|---|
| **M1** | Documentation & Architecture Finalisation | Complete `docs/`, `AGENTS.md`, `SKILL.md`s | Traceability matrix check |
| **M2** | Repository & Dev Environment | Monorepo folders, `.env.example`, Docker PostGIS | `docker compose up -d` |
| **M3** | PostgreSQL/PostGIS & Backend Foundation | Migrations, Fastify `/health`, `/ready`, `/config` | `npm test` |
| **M4** | Authentication & RBAC | Supabase JWT middleware, `users/me`, RBAC guards | Security test suite |
| **M5** | Flutter App Foundation | Material 3 theme, GoRouter, Riverpod, Dio | `flutter test` |
| **M6** | Auth & Guest Browsing Screens | Splash, Welcome, Permissions, Login/Register | Widget tests |
| **M7** | Python OSM Data Collector | `osmnx` collector for 5 OMR areas + GeoJSON | `pytest -v` |
| **M8** | Geographic Database Import | Idempotent PostGIS importer + quality metrics | Row count & `ST_IsValid` |
| **M9** | Explore, Search, Map & Area Detail | `/areas`, `/streets/search`, `/map/geojson` | Integration + widget tests |
| **M10** | Street & Infrastructure Details | `/streets/:id`, honest status badges, freshness | Widget + API tests |
| **M11** | Report Submission & Media Handling | `/reports` CRUD + 5MB photo upload | BOLA & upload tests |
| **M12** | User Report History & Profile | `/reports/mine`, edit/withdraw, delete account | E2E-02 & E2E-04 |
| **M13** | Admin Moderation Workflow | `apps/admin` SPA + `/moderation/*` endpoints | E2E-03 |
| **M14** | Offline & Caching Behaviour | Offline banner, local cache, retry | Offline widget tests |
| **M15** | Automated Testing & Security Validation | Full security matrix & E2E pass | All test suites green |
| **M16** | Deployment, Monitoring & Docs | Fly.io/Render + Vercel + Sentry + backups | Production `/ready` 200 |
