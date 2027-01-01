# StreetLens — Data Quality & Coverage Rules (Phase 2.3.5)

1. **Infrastructure Evidence Status (Separate from Freshness):**
   - `present`: Confirmed mapped in OSM or verified observation.
   - `absent`: Explicitly tagged as absent (e.g., `sidewalk=no`).
   - `unknown` / `not_mapped`: Missing OSM tags. **Never** counted as `absent`.
   - `conflicting`: Contradictory source observations.
2. **Freshness State (Independent Dimension):**
   - `current` (<= 90 days), `aging` (91–180 days), `stale` (> 180 days), `unknown`.
3. **Coverage Formula:** `mappedFootpathPercentage = (segments with footpath_status IN ('present', 'absent') / total_segments) * 100`.
4. **Accessibility:** Never promise guaranteed wheelchair accessibility from incomplete OSM tags.
