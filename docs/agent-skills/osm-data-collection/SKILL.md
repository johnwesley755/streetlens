---
name: osm-data-collection
description: Run Python OSMnx + GeoPandas pipeline to acquire, normalize, validate, and import OMR street data.
---
# Skill: `osm-data-collection`
- **Purpose:** Populate `roads`, `road_segments`, `pedestrian_segments`, and `crossings` independently of user reports.
- **When to use:** Milestones M7, M8.
- **Procedure:**
  1. Fetch OSM data for the 5 OMR pilot polygons via `osmnx`/`httpx`.
  2. Normalize tags (`footway`, `sidewalk`, `wheelchair`, `tactile_paving`, `crossing`) without fabricating `absent` from missing tags.
  3. Validate geometries with `shapely.is_valid` and export GeoJSON + CSV quality report.
  4. Upsert into PostGIS and record `collection_runs` + `data_quality_metrics`.
- **Validation:** `cd data-pipeline; pytest -v`
