# StreetLens — Data Collection Specification (Phase 2.2)

## 1. Pipeline Overview
The Python pipeline (`data-pipeline/`) runs independently of user reports for the 5 OMR pilot areas (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur).

## 2. OSM Tag Mapping Table (12 Required Attributes)
| OSM Tag | Normalized Field | Mapping | Missing-Tag Behaviour | Limitations |
|---|---|---|---|---|
| `highway` | `highway_type` | Direct string | Skip non-road ways | Classification varies |
| `footway` | `footpath_status` | `sidewalk`/`crossing` -> `present` | `unknown` | Missing != `absent` |
| `sidewalk` | `footpath_status` | `both/left/right/yes` -> `present`; `no` -> `absent` | `not_mapped` | Often untagged in Chennai |
| `surface` | `surface` | `paved/asphalt/concrete` -> normalized | `null` (`unknown`) | Condition not implied |
| `width` | `width_meters` | Numeric meters | `null` | Rarely mapped |
| `kerb` | `kerb_type` | `flush/lowered/raised` | `unknown` | Node-level only |
| `tactile_paving` | `tactile_paving` | `yes` -> `present`; `no` -> `absent` | `unknown` | Incomplete coverage |
| `lit` | `lit` | `yes` -> `present`; `no` -> `absent` | `unknown` | Working status unknown |
| `wheelchair` | `accessibility_status` | `yes/limited/no` | `unknown` | Never guarantee accessibility |
| `crossing` | `crossing_type` | `traffic_signals/zebra/unmarked` | `unknown` | Signal timing unknown |
| `smoothness` | `smoothness` | Direct enum | `unknown` | Subjective |
| `incline` | `incline` | Direct string | `unknown` | Rarely mapped |

## 3. Attribution & ODbL
OpenStreetMap data is licensed under **ODbL 1.0**; UI and API responses must display `"OpenStreetMap contributors"` attribution.
