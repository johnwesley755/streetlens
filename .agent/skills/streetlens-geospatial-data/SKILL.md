---
name: streetlens-geospatial-data
description: Run the independent Python OSM/Overpass pipeline, normalize tags, validate Shapely geometries, and import to PostGIS.
---
# StreetLens Geospatial Data Collection Skill

- **Activation:** When working on `data-pipeline/` collectors, validators, or PostGIS importers.
- **Rules:**
  1. Pipeline runs independently of the Spring Boot API and user reports.
  2. Map missing OSM tags (`sidewalk`, `wheelchair`, `tactile_paving`) to `unknown` or `not_mapped`, never `absent`.
  3. Validate all geometries with `shapely.is_valid` (`EPSG:4326`) before PostGIS upsert.
  4. Record `collection_runs` and `data_quality_metrics` for every run.
- **Commands (PowerShell):** `cd data-pipeline; pytest -v`
- **Related Skills:** `streetlens-neon-postgres`, `streetlens-core`.
