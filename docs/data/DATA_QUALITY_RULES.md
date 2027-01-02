# StreetLens — Data Quality & Coverage Rules

**Important:** **Evidence Status** and **Freshness State** are strictly separate dimensions. Freshness must never overwrite evidence status.

---

## 1. Infrastructure Evidence Status
| Value | Meaning | Counted in `mappedFootpathPercentage`? |
|---|---|---|
| `present` | Confirmed mapped in OSM or verified observation | Yes (numerator & denominator) |
| `absent` | Explicitly tagged absent (e.g., `sidewalk=no`) | Yes (numerator & denominator) |
| `unknown` | Tag present with unrecognized value or unverified | Denominator only (**never** treated as `absent`) |
| `not_mapped` | Missing OSM tag | Denominator only (**never** treated as `absent`) |
| `conflicting` | Contradictory source observations | Denominator only (flagged for review; not silently resolved) |

---

## 2. Source Timestamps & Freshness State (Independent Dimension)
StreetLens strictly separates three timestamps:
- **`source_modified_at`:** Source element last-modified timestamp (e.g., OSM metadata). **Not** proof of a physical field inspection.
- **`retrieved_at`:** UTC timestamp when StreetLens ingested the record.
- **`observed_at`:** Actual physical field observation timestamp when independently available (**nullable**; `NULL` for raw OSM imports).

Freshness State is calculated **only** from `observed_at` relative to current UTC time (never from `retrieved_at` or `source_modified_at` disguised as field verification):
- **`current`:** `0 <= age <= 90 days`
- **`aging`:** `91 <= age <= 180 days`
- **`stale`:** `age > 180 days`
- **`unknown`:** `observed_at IS NULL` (no reliable field observation timestamp)

---

## 3. Defensible Metrics & Formulas
- **Mapping Coverage (`mappedFootpathPercentage` / `data_quality_metrics.mapped_footpath_pct`):**
  Scoped strictly to **active** `road_segments` inside the same pilot area (`road_segments.is_active = true` joined to `roads` on `roads.id = road_segments.road_id AND roads.pilot_area_id = :pilot_area_id AND roads.is_active = true`):
  - `total_active_segments = count(road_segments WHERE road_segments.is_active = true AND roads.is_active = true AND roads.pilot_area_id = :pilot_area_id)`
  - `mapped_active_segments = count(road_segments WHERE road_segments.is_active = true AND roads.is_active = true AND roads.pilot_area_id = :pilot_area_id AND footpath_status IN ('present', 'absent'))`
  - `mappedFootpathPercentage = round((mapped_active_segments / NULLIF(total_active_segments, 0)) * 100, 2)`
  - Inactive segments (`is_active = false`) are excluded from **both** numerator and denominator.
  - Missing or unknown infrastructure tags (`unknown`, `not_mapped`, `conflicting`) are counted in the denominator only and **never** treated as `absent`.
  - Stored per collection run in `data_quality_metrics` (`total_segments = total_active_segments`, `mapped_footpath_pct = 0.00` when `total_active_segments == 0`).
  - If `total_active_segments == 0`, return `0.00` with UI label `"Data pending"`.
- **Crossing Count (`mapped_crossing_count`):** Total active `crossings` rows (`is_active = true`) scoped directly by `pilot_area_id`, including crossings where `road_segment_id IS NULL`. Area ownership is never derived by joining through `roads` or `road_segments`.
- **Confidence Score / Weighted Reliability:** **Not yet defined.** StreetLens intentionally avoids fabricating arbitrary numerical confidence percentages or weights until field-audit calibration data exists.
- **Source Precedence:** Currently only `OpenStreetMap` provides baseline infrastructure records while `user_reports` represent temporary/point-in-time conditions kept in a separate layer; automatic cross-source merging is not performed in MVP.

---

## 4. Conflict & Honesty Rules
- When two sources disagree on an infrastructure attribute, store both immutable rows in `infrastructure_observations` and set the segment's reconciled status to `conflicting` rather than silently overwriting.
- **Wheelchair Normalization:** `wheelchair=yes` -> `wheelchair_access='yes'`, `accessibility_status='present'`; `wheelchair=limited` -> `wheelchair_access='limited'`, `accessibility_status='unknown'` (never `conflicting`); `wheelchair=no` -> `wheelchair_access='no'`, `accessibility_status='absent'`; missing tag -> `wheelchair_access='not_mapped'`, `accessibility_status='not_mapped'`. `conflicting` is reserved strictly for contradictory observations from multiple sources.
- Never infer pedestrian crowding from vehicle traffic.
- Never claim guaranteed wheelchair accessibility from incomplete OSM tags.
