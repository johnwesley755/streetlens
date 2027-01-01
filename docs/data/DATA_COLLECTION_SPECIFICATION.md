# StreetLens — Data Collection Specification

## 1. Pipeline Overview
The Python data pipeline (`data-pipeline/`) runs independently of user reports to populate and refresh the OMR baseline:
1. **Acquire:** Query Overpass / OSM via `osmnx` and `httpx` for the 5 OMR pilot area polygons (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur).
2. **Normalize:** Map OSM tags (`highway`, `footway`, `sidewalk`, `surface`, `width`, `lit`, `kerb`, `tactile_paving`, `wheelchair`, `crossing`) into StreetLens enums (`present`, `absent`, `unknown`, `not_mapped`).
3. **Validate:** Verify geometries with `shapely` (`is_valid`, `WGS84 / EPSG:4326`), check bounding boxes, and export GeoJSON + CSV quality reports.
4. **Import:** Idempotent upsert into PostgreSQL/PostGIS (`roads`, `road_segments`, `pedestrian_segments`, `crossings`, `collection_runs`, `data_quality_metrics`).
