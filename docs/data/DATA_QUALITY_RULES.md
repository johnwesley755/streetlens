# StreetLens — Data Quality Rules

1. **No Fabrication:** Missing OSM tags (`sidewalk`, `wheelchair`, `tactile_paving`) must map to `unknown` or `not_mapped`, never `absent` or `present`.
2. **Geometry Validity:** All geometries must be valid `EPSG:4326` (`ST_IsValid = true`). Invalid polygons/lines are logged and skipped, never crashed on.
3. **Provenance:** Every imported segment links to `data_sources` and `collection_runs` with `observed_at`.
4. **Freshness:** UI displays `last_updated_at` and marks observations older than 180 days as `outdated`.
