# StreetLens — Database Design (PostgreSQL + PostGIS)

## 1. Entity-Relationship Diagram

```mermaid
erDiagram
    pilot_areas ||--o{ roads : contains
    roads ||--o{ road_segments : splits_into
    road_segments ||--o{ pedestrian_segments : has
    road_segments ||--o{ crossings : has
    road_segments ||--o{ infrastructure_observations : observed_on
    data_sources ||--o{ collection_runs : executes
    collection_runs ||--o{ source_observations : produces
    user_profiles ||--o{ user_roles : has
    roles ||--o{ user_roles : assigned_to
    user_profiles ||--o{ user_reports : submits
    user_reports ||--o{ report_media : attaches
    user_reports ||--o{ report_status_history : tracks
    user_reports ||--o{ moderation_actions : reviewed_by
```

---

## 2. Core Tables & Field Specifications

### 2.1 Geographic Data
1. **`pilot_areas`**
   - `id` (`uuid`, PK, default `gen_random_uuid()`)
   - `slug` (`varchar(64)`, NOT NULL, UNIQUE) — e.g. `perungudi`, `kandhanchavadi`, `thoraipakkam`, `sholinganallur`, `navalur`
   - `name` (`varchar(120)`, NOT NULL)
   - `city` (`varchar(80)`, NOT NULL, default `'Chennai'`)
   - `boundary` (`geometry(MultiPolygon, 4326)`, NOT NULL, GIST index)
   - `is_active` (`boolean`, NOT NULL, default `true`)
   - `created_at` (`timestamptz`, NOT NULL, default `now()`)

2. **`roads`**
   - `id` (`uuid`, PK)
   - `pilot_area_id` (`uuid`, FK -> `pilot_areas.id`, NOT NULL)
   - `osm_way_id` (`bigint`, UNIQUE)
   - `name` (`varchar(255)`, nullable)
   - `highway_type` (`varchar(64)`, NOT NULL)
   - `geometry` (`geometry(LineString, 4326)`, NOT NULL, GIST index)
   - `last_synced_at` (`timestamptz`, NOT NULL)

3. **`road_segments`**
   - `id` (`uuid`, PK)
   - `road_id` (`uuid`, FK -> `roads.id`, NOT NULL)
   - `geometry` (`geometry(LineString, 4326)`, NOT NULL, GIST index)
   - `length_meters` (`numeric(10,2)`, NOT NULL)
   - `footpath_status` (`varchar(32)`, NOT NULL, default `'unknown'`) — `present | absent | unknown | not_mapped | conflicting | outdated`
   - `accessibility_status` (`varchar(32)`, NOT NULL, default `'unknown'`)
   - `last_updated_at` (`timestamptz`, NOT NULL)

4. **`pedestrian_segments`**
   - `id` (`uuid`, PK)
   - `road_segment_id` (`uuid`, FK -> `road_segments.id`, NOT NULL)
   - `side` (`varchar(16)`, NOT NULL) — `left | right | both | unknown`
   - `surface` (`varchar(64)`, nullable)
   - `width_meters` (`numeric(5,2)`, nullable)
   - `kerb_type` (`varchar(32)`, nullable)
   - `tactile_paving` (`varchar(16)`, NOT NULL, default `'unknown'`)
   - `lit` (`varchar(16)`, NOT NULL, default `'unknown'`)
   - `geometry` (`geometry(LineString, 4326)`, NOT NULL, GIST index)

5. **`crossings`**
   - `id` (`uuid`, PK)
   - `road_segment_id` (`uuid`, FK -> `road_segments.id`, nullable)
   - `osm_node_id` (`bigint`, UNIQUE)
   - `crossing_type` (`varchar(32)`, NOT NULL, default `'unknown'`) — `traffic_signals | zebra | unmarked | island | unknown`
   - `tactile_paving` (`varchar(16)`, NOT NULL, default `'unknown'`)
   - `kerb` (`varchar(32)`, NOT NULL, default `'unknown'`)
   - `geometry` (`geometry(Point, 4326)`, NOT NULL, GIST index)

6. **`infrastructure_observations`**
   - `id` (`uuid`, PK)
   - `road_segment_id` (`uuid`, FK -> `road_segments.id`, NOT NULL)
   - `source_id` (`uuid`, FK -> `data_sources.id`, NOT NULL)
   - `attribute` (`varchar(64)`, NOT NULL)
   - `value` (`varchar(128)`, NOT NULL)
   - `confidence` (`varchar(16)`, NOT NULL, default `'medium'`)
   - `observed_at` (`timestamptz`, NOT NULL)

### 2.2 Data Provenance
7. **`data_sources`**: `id`, `name` (e.g. `OpenStreetMap`), `license`, `base_url`, `is_active`, `created_at`.
8. **`collection_runs`**: `id`, `source_id`, `pilot_area_id`, `status` (`running|success|failed`), `records_processed`, `started_at`, `finished_at`, `error_summary`.
9. **`source_observations`**: `id`, `collection_run_id`, `external_id`, `raw_tags` (`jsonb`), `created_at`.
10. **`data_quality_metrics`**: `id`, `pilot_area_id`, `collection_run_id`, `total_segments`, `mapped_footpath_pct`, `mapped_crossing_count`, `computed_at`.

### 2.3 Authentication & Users (App-Managed, Linked to Supabase Auth)
11. **`user_profiles`**
    - `id` (`uuid`, PK — matches Supabase `auth.users.id`)
    - `display_name` (`varchar(80)`, NOT NULL)
    - `account_status` (`varchar(24)`, NOT NULL, default `'active'`) — `active | suspended | deleted`
    - `preferred_area_id` (`uuid`, FK -> `pilot_areas.id`, nullable)
    - `created_at`, `updated_at`, `deleted_at`
12. **`roles`**: `id` (`uuid`, PK), `name` (`varchar(32)`, UNIQUE: `user | moderator | admin`).
13. **`user_roles`**: `user_id` (`uuid`, FK -> `user_profiles.id`), `role_id` (`uuid`, FK -> `roles.id`), `assigned_by` (`uuid`), `assigned_at` (`timestamptz`), PK `(user_id, role_id)`.

### 2.4 Reporting & Moderation
14. **`user_reports`**
    - `id` (`uuid`, PK)
    - `user_id` (`uuid`, FK -> `user_profiles.id`, NOT NULL)
    - `pilot_area_id` (`uuid`, FK -> `pilot_areas.id`, NOT NULL)
    - `road_segment_id` (`uuid`, FK -> `road_segments.id`, nullable)
    - `category` (`varchar(48)`, NOT NULL)
    - `description` (`text`, NOT NULL)
    - `status` (`varchar(24)`, NOT NULL, default `'pending'`) — `pending | approved | rejected | flagged | resolved | expired`
    - `location` (`geometry(Point, 4326)`, NOT NULL, GIST index)
    - `created_at`, `updated_at`
15. **`report_media`**: `id`, `report_id` (FK), `storage_path`, `mime_type`, `size_bytes`, `created_at`.
16. **`report_status_history`**: `id`, `report_id` (FK), `from_status`, `to_status`, `changed_by`, `reason`, `created_at`.
17. **`moderation_actions`**: `id`, `report_id` (FK), `moderator_id` (FK), `action` (`approve|reject|flag|resolve|expire`), `reason`, `created_at`.

### 2.5 Operations
18. **`audit_logs`**: `id`, `actor_id`, `action`, `target_type`, `target_id`, `metadata` (`jsonb`), `ip_address`, `created_at`.

---

## 3. Spatial Queries & Retention
- **Nearby Streets:** `WHERE ST_DWithin(geometry::geography, ST_SetSRID(ST_MakePoint($lon, $lat), 4326)::geography, $radius_m)`
- **Duplicate Report Check:** `WHERE status IN ('pending', 'approved') AND created_at > now() - interval '24 hours' AND ST_DWithin(location::geography, ST_SetSRID(ST_MakePoint($lon, $lat), 4326)::geography, 50)`
- **Account Deletion:** Soft-delete `user_profiles` (`account_status='deleted'`, `deleted_at=now()`, anonymize `display_name`), delete Supabase Auth user via Admin API, and retain anonymized approved reports or purge per user request.
