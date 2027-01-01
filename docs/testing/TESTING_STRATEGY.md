# StreetLens — Testing Strategy

## 1. Test Pyramid & Frameworks
- **Flutter (`apps/mobile`):** `flutter test` (unit, widget, Riverpod provider, GoRouter navigation, Dio mock, offline/error state tests).
- **Backend (`apps/backend`):** Vitest + Supertest + Test PostgreSQL/PostGIS (unit, API integration, RBAC, ownership, rate-limit tests).
- **Python Pipeline (`data-pipeline`):** `pytest` (OSM tag normalization, Shapely geometry validity, GeoJSON export, duplicate handling).

## 2. Windows PowerShell Test Commands
```powershell
# Backend tests
cd apps\backend; npm test

# Flutter tests
cd apps\mobile; flutter test

# Python pipeline tests
cd data-pipeline; pytest -v
```
