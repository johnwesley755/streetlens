# StreetLens — Data Quality & Coverage Rules (Phase 2.1)

1. **Honest Status Classification:**
   - `present`: Confirmed mapped in OSM or verified observation.
   - `absent`: Explicitly tagged as absent (e.g., `sidewalk=no`).
   - `unknown` / `not_mapped`: Missing OSM tags. **Never** counted as `absent`.
   - `outdated`: Observation older than 180 days.
   - `conflicting`: Contradictory source observations.
2. **Coverage Calculation:** `mappedFootpathPercentage = (segments with footpath_status IN ('present', 'absent') / total_segments) * 100`.
3. **Accessibility:** Never promise guaranteed wheelchair accessibility from incomplete OSM tags.
