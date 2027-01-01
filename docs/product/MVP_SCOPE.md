# StreetLens — MVP Scope & Feature Categorisation

**Rule:** The MVP must be achievable by one developer with AI coding assistance. No AI/ML, computer vision, complex social features, or unnecessary infrastructure.

---

## 1. Feature Categorisation Matrix

### MVP (Required for First Working Release)

| ID | Feature | User Problem | Business Value | Role | Dependencies | Complexity | Priority |
|---|---|---|---|---|---|---|---|
| **MVP-01** | **OSM Baseline Data Pipeline** | Users need useful street info on day one | Solves cold-start problem | System | Python, OSMnx, GeoPandas, PostGIS | Medium | P0 |
| **MVP-02** | **Guest Map & Layer Exploration** | Pedestrians want to inspect footpaths/crossings without signing up | Maximizes top-of-funnel adoption | Guest | PostGIS GeoJSON API, Flutter Map | High | P0 |
| **MVP-03** | **Pilot Area & Street Search** | Users need to find specific OMR streets quickly | Core navigation & discovery | Guest | Search API, debounced UI | Low | P0 |
| **MVP-04** | **Street & Segment Detail View** | Users need exact footpath, crossing, accessibility & freshness info | Core product value proposition | Guest | Segment/Observation APIs | Medium | P0 |
| **MVP-05** | **Supabase Auth (Register/Login/Reset)** | Users need accounts to submit/track reports securely | Enables trusted community input | Guest/User | Supabase Auth SDK + Backend JWT | Medium | P0 |
| **MVP-06** | **Issue Reporting + Photo Upload** | Pedestrians encounter obstructions and want to warn others | Enriches baseline data | User | Auth, Multipart/Signed Upload, PostGIS | High | P0 |
| **MVP-07** | **My Reports & Status Tracking** | Reporters want to see if their report was approved/resolved | Builds trust & retention | User | Auth, Ownership-checked API | Low | P1 |
| **MVP-08** | **Profile & Account Deletion** | Users need to manage preferences and delete their data | Privacy & store compliance | User | Supabase Auth + Backend Profile | Low | P1 |
| **MVP-09** | **Lightweight Web Admin Moderation** | Unmoderated reports risk spam/inaccuracy | Data quality & safety | Moderator/Admin | Admin API, RBAC, Web UI | Medium | P1 |
| **MVP-10** | **Offline Banner & Basic Caching** | OMR mobile connectivity can drop | Usable outdoors | Guest/User | Local cache (Hive/SharedPrefs) | Low | P1 |

---

### Phase 2 (Valuable, Post-MVP)

| ID | Feature | User Problem | Business Value | Complexity | Priority |
|---|---|---|---|---|---|
| **P2-01** | **Mapillary Street-Level Imagery** | Users want visual confirmation of street conditions | Richer context without field visits | Medium | P2 |
| **P2-02** | **TomTom Road Traffic Overlay** | Users want to see vehicle congestion alongside pedestrian data | Better commute planning | Medium | P2 |
| **P2-03** | **Push Notifications (Report Status)** | Users want instant alerts when their report is reviewed | Higher engagement | Medium | P2 |
| **P2-04** | **Offline Map Tile Caching** | Users in zero-signal zones want full map panning | Improved field reliability | High | P2 |
| **P2-05** | **Pedestrian Route Comparison** | Users want A-to-B walking route scoring | High differentiation | High | P2 |

---

### Future (Do Not Delay MVP)

| ID | Feature | Reason Deferred |
|---|---|---|
| **FUT-01** | **Computer Vision / AI Obstruction Detection** | Requires ML pipeline, training data, and GPU infra |
| **FUT-02** | **Social Following / Leaderboards / Badges** | Unnecessary complexity for core utility |
| **FUT-03** | **Crowd-sourced Pedestrian Density Heatmaps** | Requires critical mass of active users |
| **FUT-04** | **Multi-city Expansion beyond Chennai** | Pilot must validate OMR model first |

---

## 2. Detailed Feature Requirements (MVP)

### MVP-01: OSM Baseline Data Pipeline
* **Data Requirements:** OSM ways (`highway`, `footway`, `sidewalk`, `surface`, `width`, `lit`, `kerb`, `tactile_paving`, `wheelchair`, `crossing`).
* **Backend Requirements:** Idempotent import script into `pilot_areas`, `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `infrastructure_observations`, `collection_runs`.
* **Acceptance Criteria:** Running the pipeline for the 5 OMR areas produces valid GeoJSON, logs metrics, and populates PostGIS without crashing on missing tags.

### MVP-02: Guest Map & Layer Exploration
* **UI Requirements:** Interactive map centered on OMR, layer toggle sheet (Footpaths, Crossings, Obstructions, Accessibility), bottom sheet preview on tap.
* **Backend Requirements:** `GET /api/v1/map/geojson` with bounding box & layer filters.
* **Acceptance Criteria:** Guest can pan/zoom OMR, toggle layers, tap any segment/marker, and see honest status (`Present`, `Absent`, `Unknown`, `Not Mapped`).
