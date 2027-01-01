# StreetLens — Data Collection Specification

**Stack:** Python 3.11+ (`osmnx`, `geopandas`, `shapely`, `httpx`, `pandas`, `psycopg`)  
**Scope:** Independent baseline ingestion for the 5 OMR pilot areas (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur).  
**Status:** Specification only (no collector code implemented yet).

---

## 1. End-to-End Pipeline Workflow
1. **Pilot-Area Boundary Selection:** Load each active `pilot_areas.boundary` (`MultiPolygon`, `EPSG:4326`) from PostgreSQL (or versioned seed GeoJSON for initial bootstrap).
2. **Overpass / OSM Query Strategy:** Query per pilot-area bounding box/polygon via Overpass API (`httpx`), requesting:
   - `way["highway"]` (excluding `proposed`, `construction`, `raceway`)
   - `node["highway"="crossing"]` and `way["footway"="crossing"]`
   - Sidewalk/footway ways (`way["highway"="footway"]`, `way["sidewalk"]`, `way["sidewalk:left"]`, `way["sidewalk:right"]`)
3. **Rate Limiting, Retry & Backoff:** Respect Overpass usage policy (sequential per-area queries, minimum 2s pause between areas, explicit `User-Agent`, exponential backoff `2s -> 4s -> 8s -> 16s`, max 4 retries on `429`/`5xx`/timeout).
4. **Raw Source Preservation:** Save raw JSON responses locally under run-scoped artifacts (`data-pipeline/artifacts/<run_id>/<area_slug>.json`, gitignored) and store original element tags in `infrastructure_observations.raw_tags` (`jsonb`).
5. **Tag Normalization (12 Required Attributes):**

| OSM Tag | DB Field | Accepted Values -> Normalized | Missing-Tag Behaviour | Limitations |
|---|---|---|---|---|
| `highway` | `roads.highway_type` | Direct string | Skip non-road ways | Classification varies |
| `footway` | `road_segments.footpath_status` | `sidewalk`/`crossing` -> `present` | `unknown` | Missing != `absent` |
| `sidewalk` | `road_segments.footpath_status` | `both`/`left`/`right`/`yes` -> `present`; `no` -> `absent` | `not_mapped` | Often untagged in Chennai |
| `surface` | `pedestrian_segments.surface` | Lowercase trimmed enum | `null` | Condition not implied |
| `width` | `pedestrian_segments.width_meters` | Parsed numeric meters | `null` | Rarely mapped |
| `kerb` | `pedestrian_segments.kerb_type` / `crossings.kerb` | `flush`/`lowered`/`raised` | `unknown` | Usually node-level only |
| `tactile_paving` | `tactile_paving` | `yes` -> `present`; `no` -> `absent` | `unknown` | Incomplete coverage |
| `lit` | `pedestrian_segments.lit` | `yes` -> `present`; `no` -> `absent` | `unknown` | Working status unknown |
| `wheelchair` | `road_segments.wheelchair_access` & `accessibility_status` | `yes` -> `wheelchair_access='yes'`, `accessibility_status='present'`; `limited` -> `wheelchair_access='limited'`, `accessibility_status='unknown'` (**never** `conflicting`); `no` -> `wheelchair_access='no'`, `accessibility_status='absent'`; missing -> `wheelchair_access='not_mapped'`, `accessibility_status='not_mapped'`. | `not_mapped` | Never guarantee accessibility |
| `crossing` | `crossings.crossing_type` | `traffic_signals`/`zebra`/`unmarked`/`island` | `unknown` | Signal timing unknown |
| `smoothness` | `infrastructure_observations` | Lowercase string | Skip (not fabricated) | Subjective |
| `incline` | `infrastructure_observations` | Raw string | Skip (not fabricated) | Rarely mapped |

6. **Geometry Validation & Repair Policy:**
   - Ensure `EPSG:4326` (`lon`, `lat` ordering).
   - Validate every geometry with `shapely.is_valid`. Apply `shapely.make_valid` only when topology repair succeeds cleanly without collapsing a `LineString`/`MultiPolygon`; otherwise log and skip the record (never crash the run).
7. **Road Segmentation:** Split long OSM ways at intersections or attribute-change points; compute `length_meters` on a geodesic/projected calculation (`::geography` or UTM Zone 44N `EPSG:32644`).
8. **Pedestrian Segment & Sidewalk Side Interpretation:** Extract `side` (`left`, `right`, `both`, `unknown`) from `sidewalk` / `sidewalk:left` / `sidewalk:right` tags and associate with the parent `road_segment_id`.
9. **Crossing Extraction:** Extract `highway=crossing` nodes as `Point` (`EPSG:4326`), snapping `road_segment_id` to the nearest segment within 15m (leave `NULL` if none).
10. **Deduplication & Deterministic Segment Identity:**
    - `roads`: `UNIQUE osm_way_id` (`INSERT ... ON CONFLICT (osm_way_id) DO UPDATE`, sets `is_active = true`).
    - `crossings`: `UNIQUE osm_node_id` (`INSERT ... ON CONFLICT (osm_node_id) DO UPDATE`, sets `is_active = true`).
    - `road_segments`: Deterministic `source_segment_key = "osm:{osm_way_id}:seg:{geom_hash12}"`, where `geom_hash12` is the first 12 hex characters of the SHA-256 hash of the segment's canonicalized WGS84 coordinate sequence rounded to 6 decimal places (reversing vertex order so `min(start, end)` always comes first, handling both OSM node splits, attribute-change splits without OSM node IDs, and reversed source geometry direction).
    - `pedestrian_segments`: Deterministic `source_ped_key = "{source_segment_key}:ped:{side}"` (`UNIQUE`).
11. **Safe Soft-Deactivation & Complete-Snapshot Rule (Never Deactivate on Partial/Failed Runs):**
    - All 4 OSM baseline tables (`roads`, `road_segments`, `pedestrian_segments`, `crossings`) carry `is_active` (`boolean`, default `true`). Public map/API queries filter `is_active = true`.
    - **Never** deactivate existing records after an Overpass timeout, HTTP `429`, HTTP `5xx`, partial response, or incomplete pilot-area collection.
    - Only after a **complete, successfully validated snapshot** for a pilot area is parsed and upserted within that area's single PostgreSQL transaction, mark vanished `roads`, `road_segments`, `pedestrian_segments`, and `crossings` in that area as `is_active = false` (never hard-delete, preserving `user_reports` FK references).
12. **User Report Isolation:** Pipeline **never** modifies or deletes rows in `user_reports`, `report_media`, `report_status_history`, or `moderation_actions`.
13. **Partial Failure Recovery & Run Tracking:** Insert `collection_runs` (`status='running'`) at start. If 1 of 5 areas fails, commit successful areas and finish run with `status='partial'` and `error_summary`. Compute `data_quality_metrics` after each area commit.
14. **Provenance, Timestamp Distinction & ODbL Attribution:** Every `infrastructure_observations` row links to `data_sources` (`OpenStreetMap`) and strictly separates:
    - `source_modified_at`: OSM element last-modified timestamp (NOT proof of physical field inspection).
    - `retrieved_at`: UTC timestamp when StreetLens fetched the element.
    - `observed_at`: Actual physical field observation timestamp when independently available (**`NULL`** for raw OSM imports).
    UI/API must display `"© OpenStreetMap contributors"` (ODbL 1.0) and never label `source_modified_at` as a verified field inspection.

---

## 2. Non-Negotiable Data Honesty Rules
- Missing OSM tags **never** mean `absent`.
- Periodic OSM ingestion is **never** presented as real-time data.
- Vehicle traffic (future optional source) is **never** used to infer pedestrian crowding.
