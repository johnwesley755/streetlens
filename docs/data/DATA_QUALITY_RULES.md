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

## 2. Freshness State (Independent Dimension)
Calculated from `infrastructure_observations.observed_at` relative to current UTC time:
- **`current`:** `0 <= age <= 90 days`
- **`aging`:** `91 <= age <= 180 days`
- **`stale`:** `age > 180 days`
- **`unknown`:** `observed_at IS NULL` (no reliable observation timestamp)

---

## 3. Defensible Metrics & Formulas
- **Mapping Coverage (`mappedFootpathPercentage`):**
  `round((count(road_segments WHERE footpath_status IN ('present', 'absent')) / NULLIF(total_segments, 0)) * 100, 2)`
  - If `total_segments == 0`, report `0.00` with UI label `"Data pending"`.
- **Crossing Count (`mapped_crossing_count`):** Total `crossings` rows associated with roads inside the pilot area.
- **Confidence Score / Weighted Reliability:** **Not yet defined.** StreetLens intentionally avoids fabricating arbitrary numerical confidence percentages or weights until field-audit calibration data exists.
- **Source Precedence:** Currently only `OpenStreetMap` provides baseline infrastructure records while `user_reports` represent temporary/point-in-time conditions kept in a separate layer; automatic cross-source merging is not performed in MVP.

---

## 4. Conflict & Honesty Rules
- When two sources disagree on an infrastructure attribute, store both immutable rows in `infrastructure_observations` and set the segment's reconciled status to `conflicting` rather than silently overwriting.
- Never infer pedestrian crowding from vehicle traffic.
- Never claim guaranteed wheelchair accessibility from incomplete OSM tags.
