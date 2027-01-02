# StreetLens — Command Reference (Windows PowerShell)

## Backend (`apps/backend` — Java 21 + Spring Boot 3.x + Maven)
```powershell
# Run application (requires JDK 21 + env vars)
cd apps\backend; .\mvnw.cmd spring-boot:run

# Unit tests only (Maven Surefire: *Test.java / *Tests.java; excludes *IT.java)
cd apps\backend; .\mvnw.cmd test

# Integration tests only (Maven Failsafe: *IT.java, e.g. FlywayMigrationIT via Testcontainers PostGIS 16-3.4)
cd apps\backend; .\mvnw.cmd failsafe:integration-test failsafe:verify

# Full verification (unit tests + package + integration tests)
cd apps\backend; .\mvnw.cmd verify
```
> **Note:** On machines without `mvnw.cmd` / `maven-wrapper.jar` bootstrapped yet, install JDK 21 LTS and Maven, then run `mvn wrapper:wrapper` inside `apps\backend`. `FlywayMigrationIT` uses `@Testcontainers(disabledWithoutDocker = true)` — always report Docker-disabled skips separately from executed migration passes.

## Mobile (`apps/mobile` — Flutter)
```powershell
cd apps\mobile; flutter run
cd apps\mobile; flutter test
```

## Web Admin (`apps/admin` — React + Vite + TypeScript)
```powershell
cd apps\admin; npm run dev
cd apps\admin; npm test
```

## Data Pipeline (`data-pipeline` — Python 3.11+)
```powershell
cd data-pipeline; python -m collectors.osm_collector --area all
cd data-pipeline; pytest -v
```
