# StreetLens — System Architecture (Phase 2)

## 1. High-Level Architecture
StreetLens uses a decoupled 4-component architecture:
1. **Mobile App (`apps/mobile`):** Flutter (Dart), Material 3, Riverpod, GoRouter, Dio, `flutter_map` (OSM tiles), `flutter_secure_storage`, `firebase_auth`, `google_sign_in`.
2. **Backend API (`apps/backend`):** Java 21 LTS, Spring Boot 3.x (Modular Monolith), Spring Security, Maven, Spring Data JPA, Hibernate, Flyway, Jakarta Bean Validation, `springdoc-openapi`, Firebase Admin SDK.
3. **Web Admin (`apps/admin`):** Lightweight React + Vite + TypeScript SPA for Moderators and Administrators.
4. **Data Pipeline (`data-pipeline/`):** Python 3.11+ (`osmnx`, `geopandas`, `shapely`, `httpx`, `pandas`, `psycopg`). Independent of Spring Boot API.

```mermaid
flowchart LR
    M["Flutter Mobile App\n(Android / iOS)\nfirebase_messaging"] -->|HTTPS + App JWT| API["Spring Boot 3.x API\n(Java 21 ARM64 Monolith\n+ Outbox Workers)"]
    A["Web Admin\n(React + Vite)"] -->|HTTPS + App JWT| API
    M -->|Google Sign-In| FB["Firebase Auth &\nFCM (Same Project)"]
    API -->|Verify ID Token &\nFCM HTTP v1| FB
    API -->|POST /v3/smtp/email\napi-key header| BREVO["Brevo\nTransactional API"]
    M -->|Signed Direct Upload| CLD["Cloudinary"]
    API -->|Sign & Verify Upload| CLD
    API -->|JPA / Flyway| DB[("Neon PostgreSQL + PostGIS\n(External + Notifications)")]
    PY["Python Data Pipeline\n(OSMnx + GeoPandas)"] -->|Batch Upsert| DB
```
