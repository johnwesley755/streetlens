# StreetLens — Requirement Traceability Matrix

Every functional and non-functional requirement in `docs/product/PRD.md` maps to real journeys, screens, OpenAPI operations, database tables, security controls, acceptance criteria, test scenarios, and MVP scope items.

| Requirement ID | User Journey | Screen ID | API Operation(s) | Database Tables | Security Ref | Acceptance Criterion | Test ID(s) | MVP Scope | Milestone |
|---|---|---|---|---|---|---|---|---|---|
| `GEO-001` | Journey 1 | `S-04` (`/explore`) | `GEO-01`, `GEO-02`, `GEO-08` | `pilot_areas`, `roads`, `data_quality_metrics` | Public | `AC-01` | `E2E-01` | `MVP-03` | M15 |
| `GEO-002` | Journey 2 | `S-05` (`/search`) | `GEO-03`, `GEO-04` | `roads`, `road_segments` | Public | `AC-01` | `SEC-08`, `E2E-01` | `MVP-03` | M15 |
| `MAP-001` | Journey 1 | `S-06` (`/map`) | `GEO-07` | `road_segments`, `pedestrian_segments`, `crossings`, `user_reports` | Public | `AC-01` | `E2E-01` | `MVP-02` | M16 |
| `MAP-002` | Journey 2 | `S-07` (`/streets/:id`) | `GEO-05`, `GEO-06` | `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `infrastructure_observations`, `user_reports` | Public | `AC-02` | `E2E-01` | `MVP-04` | M16 |
| `AUTH-001` | Journey 3 | `S-03` (`/auth/login`) | `AUTH-04`, `AUTH-05` | `user_profiles`, `roles`, `user_roles`, `refresh_tokens` | `SEC-001` | `AC-03` | `E2E-02`, `SEC-06` | `MVP-05` | M6, M10 |
| `AUTH-002` | Journey 3 | `S-03` (`/auth/register`, `/auth/otp-verify`) | `AUTH-01`, `AUTH-02`, `AUTH-03` | `email_otp_challenges`, `user_profiles`, `user_roles`, `refresh_tokens` | `SEC-001` | `AC-03` | `E2E-02`, `SEC-09` | `MVP-05` | M7, M8 |
| `AUTH-003` | Journey 3, 7 | All protected (`S-01`, `S-08`..`S-10`) | `AUTH-05`, `AUTH-06`, `AUTH-07` | `refresh_tokens` | `SEC-001` | `AC-03` | `E2E-02`, `SEC-06`, `SEC-10` | `MVP-05` | M8, M11 |
| `USR-001` | Journey 7 | `S-10` (`/profile`) | `USR-01`, `USR-02`, `USR-03` | `user_profiles`, `refresh_tokens`, `audit_logs` | `SEC-001` | `AC-08` | `E2E-04`, `SEC-05` | `MVP-08` | M19 |
| `RPT-001` | Journey 4 | `S-08` (`/reports/new`), `S-09` | `RPT-01`, `RPT-04`, `RPT-05`, `RPT-06`, `RPT-07` | `user_reports`, `report_media`, `report_status_history` | `SEC-001` | `AC-04` | `E2E-03`, `SEC-01`, `SEC-02`, `SEC-07`, `SEC-11` | `MVP-06` | M17, M18 |
| `RPT-08` | Journey 4 | `S-08` (`/reports/new`), `S-09` | `RPT-08` (`POST /reports/{id}/submit`) | `user_reports`, `report_status_history` | `SEC-001` | `AC-04` | `E2E-03`, `SEC-01` | `MVP-06` | M17 |
| `RPT-002` | Journey 5 | `S-09` (`/reports`, `/reports/:id`) | `RPT-02`, `RPT-03`, `RPT-04`, `RPT-05` | `user_reports`, `report_media`, `report_status_history` | `SEC-001` | `AC-05` | `E2E-05`, `SEC-01`, `SEC-12` | `MVP-07` | M19 |
| `RPT-09` | Journey 5 | `S-09` (`/reports/:id`) | `RPT-09` (`POST /reports/{id}/withdraw`) | `user_reports`, `report_status_history` | `SEC-001` | `AC-05` | `E2E-05`, `SEC-01`, `SEC-12` | `MVP-07` | M19 |
| `MOD-001` | Journey 6 | Web Admin (`/queue`, `/reports/:id`) | `MOD-01`..`MOD-07` | `user_reports`, `report_status_history`, `moderation_actions`, `audit_logs` | `SEC-001` | `AC-06` | `E2E-03`, `SEC-03`, `SEC-13` | `MVP-09` | M20 |
| `ADM-001` | Journey 6 | Web Admin (`/admin/*`) | `ADM-01`..`ADM-04` | `collection_runs`, `data_quality_metrics`, `audit_logs`, `user_roles` | `SEC-001` | `AC-06` | `SEC-04`, `E2E-06` | `MVP-09` | M20 |
| `DATA-001` | N/A (Pipeline) | Web Admin (`/admin/collection-runs`, `/admin/data-quality`) | `ADM-01`, `ADM-02` | `data_sources`, `collection_runs`, `pilot_areas`, `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `infrastructure_observations`, `data_quality_metrics` | Backend/CLI least-privilege DB creds | `AC-07` | `E2E-06` | `MVP-01` | M13, M14 |
| `OFF-001` | Journey 1 | All mobile (`S-01`..`S-12`) | `SYS-01`..`SYS-03` | Local device cache | Public config | `AC-01` | `E2E-01` | `MVP-10` | M21 |
| `SEC-001` | All | All protected | All protected | `user_profiles`, `user_roles`, `refresh_tokens`, `email_otp_challenges`, `audit_logs` | `SEC-001` | `AC-03`..`AC-06` | `SEC-01`..`SEC-20` | `MVP-05`..`MVP-12` | M22 |
| `NOTIF-001` | Journey 8 | `S-04`, `S-09`, `S-11`, `S-12` | `NTF-03`..`NTF-08` | `notifications`, `notification_preferences`, `notification_outbox` | `SEC-001` | `AC-10` | `E2E-07`, `SEC-14` | `MVP-11` | M24 |
| `NOTIF-002` | Journey 7, 8 | `S-11`, `S-12` | `NTF-01`, `NTF-02`, `AUTH-06`, `AUTH-07` | `device_registrations`, `notification_outbox`, `notification_deliveries` | `SEC-001` | `AC-10`, `AC-11` | `E2E-07`, `E2E-08`, `SEC-14`..`SEC-16`, `SEC-18`..`SEC-20` | `MVP-11` | M24, M25 |
| `EMAIL-001` | Journey 3, 8 | `S-03`, `S-12` | `AUTH-01`..`AUTH-03`, `NTF-07`, `NTF-08` | `email_otp_challenges`, `email_outbox`, `email_daily_usage` | `SEC-001` | `AC-09`, `AC-10` | `E2E-02`, `E2E-07`, `SEC-09`, `SEC-17` | `MVP-12` | M23 |
| `PERF-001` | Journey 1, 2 | `S-04`..`S-07` | `GEO-01`..`GEO-08` | Spatial `GIST` indexes | N/A | N/A (Phase 3+ benchmark) | N/A (Phase 3+) | `MVP-02`..`MVP-04` | M16, M23 |
| `A11Y-001` | All | `S-01`..`S-12`, Web Admin | N/A | N/A | N/A | N/A (UI audit) | N/A (Phase 3+) | `MVP-02`..`MVP-09` | M15..M20 |
