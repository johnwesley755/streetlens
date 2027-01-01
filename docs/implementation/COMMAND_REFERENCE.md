# StreetLens — Command Reference (Windows PowerShell)

## Backend (`apps/backend` — Java 21 + Spring Boot 3.x + Maven)
```powershell
cd apps\backend; .\mvnw.cmd spring-boot:run
cd apps\backend; .\mvnw.cmd test
```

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
