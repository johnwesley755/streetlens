# StreetLens — Testing Strategy

## 1. Test Pyramid & Frameworks
- **Spring Boot (`apps/backend`):** JUnit 5 + Spring Boot Test + MockMvc + Testcontainers/Neon test DB (controller, service, repository, Spring Security JWT/Firebase, RBAC, BOLA/IDOR, Flyway `V1`..`V6` migration tests, partial unique index & re-registration after logout, dual HMAC/encryption key rotation, mocked Brevo REST + pessimistic quota ledger + `BREVO_QUOTA_TIMEZONE` + `idempotencyKey`, mocked FCM HTTP v1 `UNREGISTERED` vs `INVALID_ARGUMENT`, pure-DB `notification_outbox` expansion with `permission_status='granted'`, `SKIP LOCKED` + fencing `claim_token` delivery/email recovery, soft-delete cleanup, rollback isolation).
- **Flutter (`apps/mobile`):** `flutter test` (unit, widget, Riverpod provider, GoRouter navigation, Dio `AuthInterceptor`, offline/error state tests, `S-11`/`S-12` notification centre & preferences, contextual Android 13+ permission & resume sync, foreground/background/terminated tap routing, duplicate-display prevention, atomic logout w/ `deviceRegistrationId` & offline logout cache cleanup).
- **Python Pipeline (`data-pipeline`):** `pytest` (OSM tag normalization, Shapely geometry validity, GeoJSON export, duplicate handling).

## 2. Windows PowerShell Test Commands
```powershell
# Spring Boot unit tests only (Surefire: *Test.java / *Tests.java)
cd apps\backend; .\mvnw.cmd test

# Spring Boot integration tests only (Failsafe: *IT.java, incl. FlywayMigrationIT on postgis/postgis:16-3.4)
cd apps\backend; .\mvnw.cmd failsafe:integration-test failsafe:verify

# Spring Boot full verification (unit + package + integration)
cd apps\backend; .\mvnw.cmd verify

# Flutter mobile tests
cd apps\mobile; flutter test

# Python pipeline tests
cd data-pipeline; pytest -v
```
