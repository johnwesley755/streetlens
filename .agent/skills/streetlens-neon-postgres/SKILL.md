---
name: streetlens-neon-postgres
description: Configure Neon PostgreSQL + PostGIS, Flyway migrations, Spring Data JPA, and spatial queries.
---
# StreetLens Neon PostgreSQL & PostGIS Skill

- **Activation:** When writing Flyway migrations, JPA entities, or PostGIS spatial queries.
- **Rules:**
  1. Flyway (`database/migrations/` or `src/main/resources/db/migration`) is the single source of truth. Never alter production schema manually.
  2. Use `EPSG:4326` (`geometry(Point/LineString/MultiPolygon, 4326)`) with `GIST` indexes; cast to `::geography` for meter-based `ST_DWithin` queries.
  3. Always use `sslmode=require` for Neon connections; load credentials from environment variables.
- **Verification:** Verify PostGIS extension availability on the target Neon plan before deployment (`NEEDS VERIFICATION`).
- **Related Skills:** `streetlens-geospatial-data`, `streetlens-springboot-backend`.
