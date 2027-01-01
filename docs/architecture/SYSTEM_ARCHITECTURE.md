# StreetLens — System Architecture

## 1. High-Level Architecture

StreetLens uses a decoupled 4-component architecture:
1. **Mobile App (`apps/mobile`):** Flutter (Dart), Material 3, Riverpod, GoRouter, Dio, `flutter_map` (OpenStreetMap tiles), `flutter_secure_storage`, `supabase_flutter`.
2. **Backend API (`apps/backend`):** Node.js 22 LTS, TypeScript, **Fastify** (selected over Express for native schema validation, performance, and structured Pino logging), Zod/TypeBox, `pg` / Drizzle or Knex with raw PostGIS SQL.
3. **Web Admin (`apps/admin`):** Lightweight React + Vite + TypeScript SPA for Moderators and Administrators (separate from mobile app).
4. **Data Pipeline (`data-pipeline/`):** Python 3.11+, `httpx`, `pandas`, `geopandas`, `shapely`, `osmnx`, `psycopg`. Runs independently on schedule or manually.

```mermaid
flowchart LR
    M["Flutter Mobile App\n(Android / iOS)"] -->|HTTPS + JWT| API["Node.js Fastify API\n(TypeScript)"]
    A["Web Admin\n(React + Vite)"] -->|HTTPS + JWT| API
    M -->|Auth SDK| SUPA["Supabase Auth"]
    A -->|Auth SDK| SUPA
    API -->|Verify JWT JWKS| SUPA
    API -->|SQL / PostGIS| DB[("PostgreSQL 16 + PostGIS 3.4")]
    API -->|Signed URLs / Upload| OBJ["Object Storage\n(Supabase Storage / S3)"]
    PY["Python Data Pipeline\n(OSMnx + GeoPandas)"] -->|Batch Upsert| DB
```

---

## 2. Technology Choices & Justifications

- **Fastify over Express:** Built-in JSON schema validation, 2x+ throughput, first-class TypeScript support, and native Pino structured logging.
- **Supabase Auth over Custom Auth:** Eliminates password hashing, email verification, and token rotation boilerplate while keeping user roles/permissions in our own PostgreSQL `roles` / `user_roles` tables (never trusting client-editable `user_metadata`).
- **PostgreSQL + PostGIS:** Industry standard for spatial queries (`ST_DWithin`, `ST_Intersects`, `ST_AsGeoJSON`, `GIST` indexes).
- **`flutter_map` over Google Maps SDK:** Zero per-load map licensing fees for MVP, native GeoJSON/polyline rendering, and clean OSM attribution.
