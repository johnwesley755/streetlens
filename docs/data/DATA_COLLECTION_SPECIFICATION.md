# StreetLens — Data Collection Specification

**Stack:** Python 3.11+ (`osmnx`, `geopandas`, `shapely`, `httpx`, `pandas`, `psycopg`)  
**Scope:** Independent baseline ingestion for the 5 OMR pilot areas (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur).  
**Status:** Specification only (no collector code implemented yet).

---

## 1. End-to-End Pipeline Workflow
1. **Pilot-Area Boundary Selection:** Load each active DB column `pilot_areas.boundary` (`MultiPolygon`, `EPSG:4326`) into a Shapely variable named **`pilot_area_polygon`**. *Important distinction:* DB column `pilot_areas.boundary` stores the **complete 2D `MultiPolygon`**, whereas Shapely's `geometry.boundary` property returns only the **1D perimeter ring**. Always clip against `pilot_area_polygon`, **never** against `pilot_area_polygon.boundary`.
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

6. **Geometry Validation, Clipping & Repair Policy:**
   - Ensure `EPSG:4326` (`lon`, `lat` ordering).
   - Validate every geometry with `shapely.is_valid`. Apply `shapely.make_valid` only when topology repair succeeds cleanly; otherwise log, increment skipped-invalid count, and do **not** treat that record as vanished during reconciliation.
   - **Clipped intersection outputs (`shapely.intersection(road_geom, pilot_area_polygon)` — full 2D polygon, NOT `.boundary` perimeter):**
     - *Worked example:* clipping `LINESTRING(0 0.5, 2 0.5)` against `pilot_area_polygon = POLYGON((0 0, 1 0, 1 1, 0 1, 0 0))` yields `LINESTRING(0 0.5, 1 0.5)`. Calling `pilot_area_polygon.boundary` would erroneously yield only the 0D crossing point `POINT(1 0.5)` (and `POINT(0 0.5)`).
     - `LineString`: promote to single-part `MultiLineString` for `roads.geometry`; keep `LineString` for `road_segments.geometry`.
     - `MultiLineString`: store intact in `roads.geometry` (preserving every disconnected component); extract each `LineString` member as its own `road_segments` row.
     - `GeometryCollection`: extract only linear components (`LineString` / `MultiLineString`), drop 0D `Point` / `MultiPoint` boundary touches, merge linear components into `MultiLineString`.
     - Empty or zero-dimensional (`Point` / `MultiPoint`) intersection: skip (touches boundary only; does not traverse the pilot area).
7. **Road Segmentation:** Split long OSM ways at intersections or attribute-change points; compute `length_meters` on a geodesic/projected calculation (`::geography` or UTM Zone 44N `EPSG:32644`).
8. **Pedestrian Segment & Sidewalk Side Interpretation:** Extract `side` (`left`, `right`, `both`, `unknown`) from `sidewalk` / `sidewalk:left` / `sidewalk:right` tags and associate with the parent `road_segment_id`.
9. **Crossing Extraction & Direct Pilot-Area Ownership:** Extract `highway=crossing` nodes as `Point` (`EPSG:4326`) with direct **`pilot_area_id`** ownership even when `road_segment_id IS NULL` (no segment within 15m snap). Pilot-area polygons are authoritative and non-overlapping; if a crossing lies strictly on a shared boundary or overlapping polygon, assign ownership deterministically to the pilot area with the lexicographically smallest `slug` (e.g., `kandhanchavadi` < `navalur` < `perungudi` < `sholinganallur` < `thoraipakkam`).
10. **Pilot-Area Road Ownership, Deduplication & Deterministic Segment Identity:**
    - **Chosen Road Ownership Model (Area-Clipped):** Arterial OSM ways crossing multiple pilot areas (e.g., OMR) are clipped to the complete 2D **`pilot_area_polygon`** (`shapely.intersection(road_geom, pilot_area_polygon)`, never Shapely `.boundary`) and stored as **`geometry(MultiLineString, 4326)`** with `osm_way_id NOT NULL` and composite **`UNIQUE (pilot_area_id, osm_way_id)`** (`INSERT ... ON CONFLICT (pilot_area_id, osm_way_id) DO UPDATE`, setting `is_active = true`). An upsert **never** silently reassigns a road from one pilot area to another.
    - **Shared-Boundary Road Ownership:** If a clipped linear component lies *coincidentally* along a shared boundary between two pilot areas, assign **one deterministic canonical owner**: the pilot area with the **lexicographically smallest `slug`** (consistent with the `crossings` boundary tie-break rule), preventing duplicate rendering and cross-area deactivation conflicts.
    - **`crossings`:** `osm_node_id NOT NULL` with composite **`UNIQUE (pilot_area_id, osm_node_id)`** (`ON CONFLICT (pilot_area_id, osm_node_id) DO UPDATE`, setting `is_active = true`).
    - **`road_segments`:** Area-scoped deterministic **`source_segment_key = "osm:{pilot_area_slug}:{osm_way_id}:seg:{geom_hash12}"`** (`UNIQUE`), where `geom_hash12` is the first 12 hex chars of SHA-256 over the canonicalized WGS84 vertex sequence rounded to 6 decimal places (~0.11m), reversing vertex order so `min(start_coord, end_coord)` comes first:
      - Handles reversed source LineString direction, intersection splits, and attribute-change splits without OSM node IDs.
      - **Duplicate geometry & hash collisions:** Deduplicate exact identical canonicalized geometries within the same `(pilot_area_id, osm_way_id)` batch before upsert. If two *distinct* canonicalized vertex sequences ever collide on the same 12-hex prefix (48-bit), compare full canonical coordinate strings and deterministically suffix `:c2`, `:c3`, etc. (sorted lexicographically).
      - **Limitation:** A genuine OSM geometry edit (> 0.11m vertex move) produces a new `geom_hash12`; the old segment is soft-deactivated (`is_active = false`) during complete-snapshot reconciliation while preserving any historical `user_reports` FK references.
    - **`pedestrian_segments`:** Deterministic **`source_ped_key = "{source_segment_key}:ped:{side}"`** (`UNIQUE`).
11. **Safe Area-Scoped Reconciliation & Complete-Snapshot Gate:**
    - All 4 OSM baseline tables (`roads`, `road_segments`, `pedestrian_segments`, `crossings`) carry `is_active` (`boolean`, default `true`). Public map/API queries filter `is_active = true`.
    - Stale-record deactivation (`is_active = false`) is strictly **area-scoped to `pilot_area_id`** — running Perungudi can **never** deactivate a crossing or road owned by Navalur.
    - **Four mandatory conditions** (complete, successfully validated snapshot) must all hold before reconciling a pilot area:
      1. All required Overpass queries for that area returned HTTP `200`.
      2. Response payload is complete, valid JSON with an `elements` list **and no payload-level Overpass error indicators** (reject responses containing an error/timeout/memory/runtime `"remark"`, even on HTTP `200`).
      3. Geometry and required-tag validation passed with **zero skipped/invalid source records** (`skipped_invalid_count == 0`). A source record that failed validation or was skipped must **never** be deactivated as a vanished record; if any record fails validation, skip stale deactivation for that area and mark `collection_runs.status = 'partial'`.
      4. Upserts + deactivation + `data_quality_metrics` execute inside **one** PostgreSQL transaction that commits atomically.
    - **Never** deactivate existing records after an Overpass timeout, HTTP `429`, HTTP `5xx`, HTTP `200` payload-level Overpass `"remark"` error, partial/truncated response, failed/skipped geometry validation, or incomplete area collection. On failure, roll back that area's transaction, keep existing `is_active = true` rows intact, log `error_summary` in `collection_runs`, and let other pilot areas commit independently (`status = 'partial'` if at least one area succeeded, `'failed'` if all failed).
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
