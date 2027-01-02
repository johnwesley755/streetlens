# StreetLens — Testing Strategy (Phase 2)

## 1. Test Pyramid & Frameworks
- **Spring Boot (`apps/backend`):** JUnit 5 + Spring Boot Test + MockMvc + Testcontainers/Neon test DB (controller, service, repository, Spring Security JWT/Firebase, RBAC, BOLA/IDOR, Flyway `V1`..`V6` migration tests, mocked Brevo REST + quota ledger + `idempotencyKey`, mocked FCM HTTP v1 `UNREGISTERED` vs `INVALID_ARGUMENT`, `SKIP LOCKED` + fencing `claim_token` outbox recovery, soft-delete cleanup, rollback isolation).
- **Flutter (`apps/mobile`):** `flutter test` (unit, widget, Riverpod provider, GoRouter navigation, Dio `AuthInterceptor`, offline/error state tests, `S-11`/`S-12` notification centre & preferences, contextual Android 13+ permission, foreground/background/terminated tap routing, duplicate-display prevention, logout/account-switch cache cleanup).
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
