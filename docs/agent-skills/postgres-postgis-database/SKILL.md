---
name: postgres-postgis-database
description: Author PostgreSQL + PostGIS migrations, spatial indexes, and ownership-safe queries.
---
# Skill: `postgres-postgis-database`
- **Purpose:** Manage `database/migrations/` and spatial queries per `docs/architecture/DATABASE_DESIGN.md`.
- **When to use:** Milestones M2, M3, M8, M11.
- **Procedure:**
  1. Write forward-only SQL migration with `EPSG:4326` geometry columns and `GIST` indexes.
  2. Add foreign keys and `NOT NULL` / `CHECK` constraints.
  3. Test migration and spatial queries (`ST_DWithin`, `ST_AsGeoJSON`, `ST_IsValid`).
- **Validation:** Run migration against local Docker PostGIS and verify `ST_IsValid`.
