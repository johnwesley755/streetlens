# StreetLens — Product Requirements Document (PRD)

**Version:** 1.0.0  
**Status:** Approved for Implementation Planning  
**Target Platform:** Android (MVP), iOS-compatible architecture  
**Geographic Scope (Pilot):** OMR (Old Mahabalipuram Road), Chennai, Tamil Nadu, India  

---

## 1. Documentation Audit

* **Existing Files:** None. The repository `streetlens` was initialized as an empty workspace.
* **Existing Decisions:** None prior to this package.
* **Missing Requirements Resolved Here:** Complete MVP scope, 5-area OMR pilot boundaries, Supabase Auth + Node.js/Fastify + PostgreSQL/PostGIS architecture, screen-by-screen specifications, API contracts, data provenance rules, and automated testing strategy.
* **Implementation Assumptions Requiring Validation:**
  1. OSM coverage density along OMR (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur) varies; baseline import will reveal exact tag completeness.
  2. Supabase Free Tier limits and Fly.io / Render / Railway current pricing as of 2027-01-01 (`NEEDS VERIFICATION` before production provisioning).
  3. TomTom Traffic API or Mapillary API access keys/quotas (`NEEDS VERIFICATION` — both are strictly optional and non-blocking for MVP).

---

## 2. Product Vision & Principles

### 2.1 Vision
StreetLens is a mobile-first street intelligence and pedestrian exploration application. It helps pedestrians, commuters, and persons with mobility needs understand the walking environment along OMR (Old Mahabalipuram Road), Chennai, *before* they travel through a location.

### 2.2 Initial Pilot Areas (OMR Corridor)
1. **Perungudi**
2. **Kandhanchavadi**
3. **Thoraipakkam**
4. **Sholinganallur**
5. **Navalur**

### 2.3 Core Product Principles (Non-Negotiable)
1. **Day-One Utility:** A user must receive useful street and infrastructure information even before any community member submits a report. Baseline data comes from OpenStreetMap (OSM) and permitted public sources.
2. **Guest-First Exploration:** Basic browsing, searching, and map exploration must work without account creation or mandatory GPS permission.
3. **Strict Domain Separation:** Never conflate:
   - Vehicle traffic (road congestion)
   - Pedestrian crowding (footfall density)
   - Pedestrian infrastructure (footpaths, crossings, kerbs, tactile paving)
   - Temporary pedestrian obstructions (waterlogging, parked vehicles, construction)
4. **Honest Data Representation:**
   - Never infer pedestrian crowd density from vehicle traffic.
   - Never treat missing infrastructure data (`unknown` / `not_mapped`) as proof that infrastructure does not exist (`absent`).
   - Never promise guaranteed wheelchair accessibility based on incomplete OSM tags.
   - Always surface data source and last-updated freshness.

---

## 3. Target Users & Roles

| Role | Description | Key Capabilities |
|---|---|---|
| **Guest** | Unauthenticated mobile user | Browse pilot areas, search streets, view map layers, view street/segment details & freshness, view approved community reports. |
| **Registered User** | Authenticated mobile user (email verified) | All Guest capabilities + submit issue reports, upload photos, view/edit/withdraw own reports, manage profile & preferences, delete account. |
| **Moderator** | Trusted reviewer (web admin) | Review pending reports, approve/reject/flag/resolve/expire reports, view moderation history. |
| **Administrator** | System operator (web admin) | All Moderator capabilities + manage pilot areas, data sources, trigger/view collection runs, view data quality metrics, manage user roles, view audit logs. |

---

## 4. Core Functional Requirements

### 4.1 Geographic & Infrastructure Exploration
- **Pilot Area Selection:** Users can select any of the 5 OMR pilot areas or view the full corridor.
- **Interactive Map:** Map-centric primary interface displaying roads, footpath segments, pedestrian crossings, accessibility indicators, and approved obstruction reports.
- **Layer Controls:** Users can toggle layers (Footpaths, Crossings, Obstructions, Accessibility).
- **Street & Segment Detail:** Tapping a street or segment reveals footpath presence/continuity, surface, width, kerb/tactile paving, lighting, crossings, data source, freshness timestamp, and active approved reports.
- **Honest Status Badges:** Every attribute displays one of: `Present`, `Absent`, `Unknown`, `Not Mapped`, `Conflicting`, or `Outdated`.

### 4.2 Search & Discovery
- **Debounced Search (300ms):** Search streets by name or area within OMR pilot bounds.
- **Filters:** Filter by pilot area, footpath availability, or active obstructions.
- **Recent Searches:** Stored locally on device (max 10 items).

### 4.3 Community Issue Reporting (Authenticated)
- **Categories:**
  1. `blocked_footpath` (Blocked footpath)
  2. `damaged_footpath` (Damaged footpath)
  3. `construction_obstruction` (Construction obstruction)
  4. `waterlogging` (Waterlogging)
  5. `parked_vehicle_obstruction` (Parked vehicle obstruction)
  6. `missing_or_damaged_crossing` (Missing or damaged crossing)
  7. `other_pedestrian_issue` (Other pedestrian issue)
- **Workflow:** Select location (GPS or map pin) -> Select category -> Add description -> Optionally attach 1–3 photos (JPEG/PNG/WebP, max 5MB each) -> Duplicate check warning -> Review & Submit.
- **Status Lifecycle:** `pending` -> `approved` / `rejected` / `flagged`; `approved` -> `resolved` / `expired`.

### 4.4 Offline & Caching Behaviour
- Cache pilot areas, recent street details, and user's own report list locally.
- Display clear offline banner when disconnected; disable report submission when offline (or queue/retry clearly — in MVP, explicit retry with clear offline state).
- Never silently present stale cached data as live.

---

## 5. Non-Functional Requirements

- **Performance:** Map initial render < 2.0s on mid-range Android; API p95 response < 300ms for geography queries.
- **Security:** Supabase Auth JWT verified server-side on every protected endpoint; RBAC enforced in backend; BOLA/IDOR prevented via ownership checks; no secrets in Flutter binary.
- **Accessibility:** WCAG AA contrast, minimum 48x48dp touch targets, semantic screen-reader labels, text scaling support up to 200%.
- **Reliability:** Graceful degradation when backend or map tiles are unreachable.
