# StreetLens — Requirement Traceability Matrix

| Requirement ID | Requirement | Screen ID | API ID | Database Tables | Test ID | Milestone |
|---|---|---|---|---|---|---|
| GEO-001 | List OMR pilot areas & browse area streets (no GPS) | `S-04` (`/explore`) | `GEO-01`, `GEO-02`, `GEO-08` | `pilot_areas`, `roads`, `data_quality_metrics` | `E2E-01` | M15 |
| GEO-002 | Debounced street search | `S-05` (`/search`) | `GEO-03`, `GEO-04` | `roads`, `road_segments` | `SEC-08` | M15 |
| MAP-001 | Interactive map & layers | `S-06` (`/map`) | `GEO-07` | `road_segments`, `crossings`, `user_reports` | `E2E-01` | M16 |
| MAP-002 | Honest status badges & freshness | `S-07` (`/streets/:id`) | `GEO-05`, `GEO-06` | `pedestrian_segments`, `infrastructure_observations` | `AC-02` | M16 |
| AUTH-001 | Firebase Google Sign-In -> App JWT | `S-03` (`/auth/login`) | `AUTH-04`, `AUTH-05` | `user_profiles`, `user_roles`, `refresh_tokens` | `E2E-02` | M6, M10 |
| AUTH-002 | Email OTP registration -> App JWT | `S-03` (`/auth/register`) | `AUTH-01`..`AUTH-03` | `email_otp_challenges`, `user_profiles`, `refresh_tokens` | `E2E-02` | M7, M8 |
| AUTH-003 | Central Dio AuthInterceptor | All | All protected | N/A | `FL-INT-01` | M11 |
| RPT-001 | Draft-first issue reporting + Cloudinary photo | `S-08` (`/reports/new`) | `RPT-01`, `RPT-06`, `RPT-07`, `RPT-08` | `user_reports`, `report_media` | `SEC-07`, `E2E-03` | M17, M18 |
| RPT-002 | My Reports & edit/withdraw (`withdrawn`) | `S-09` (`/reports`) | `RPT-02`..`RPT-05` | `user_reports`, `report_status_history` | `SEC-01` | M19 |
| MOD-001 | Web Admin moderation queue | `apps/admin` | `MOD-01`..`MOD-07` | `moderation_actions`, `audit_logs` | `SEC-03`, `E2E-03` | M20 |
| OFF-001 | Offline banner & local cache | All | `SYS-03` | Local cache | `FL-OFF-01` | M21 |
