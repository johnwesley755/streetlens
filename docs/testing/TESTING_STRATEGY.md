# StreetLens — Testing Strategy (Phase 2)

## 1. Test Pyramid & Frameworks
- **Flutter (`apps/mobile`):** `flutter test` (unit, widget, Riverpod provider, GoRouter navigation, Dio `AuthInterceptor`, offline/error state tests).
- **Spring Boot (`apps/backend`):** JUnit 5 + Spring Boot Test + MockMvc + Testcontainers/Neon test DB (controller, service, repository, Spring Security JWT/Firebase, RBAC, BOLA/IDOR, Flyway migration tests).
- **Python Pipeline (`data-pipeline`):** `pytest` (OSM tag normalization, Shapely geometry validity, GeoJSON export, duplicate handling).

## 2. Windows PowerShell Test Commands
```powershell
# Spring Boot backend tests
cd apps\backend; .\mvnw.cmd test

# Flutter mobile tests
cd apps\mobile; flutter test

# Python pipeline tests
cd data-pipeline; pytest -v
```
