# StreetLens — MVP Scope

| Feature ID | Category | Description | Role | Screen | API | DB Tables | Priority | Complexity |
|---|---|---|---|---|---|---|---|---|
| **MVP-01** | MVP | Python OSM Baseline Pipeline | System | N/A | N/A | `pilot_areas`, `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `infrastructure_observations`, `data_sources`, `collection_runs`, `data_quality_metrics` | P0 | Medium |
| **MVP-02** | MVP | Guest Map & Layer Exploration | Guest | `S-06` (`/map`) | `GEO-07` | `road_segments`, `pedestrian_segments`, `crossings`, `user_reports` | P0 | High |
| **MVP-03** | MVP | Pilot Area Selection (no GPS) & Street Search | Guest | `S-04`, `S-05` | `GEO-01`..`GEO-04`, `GEO-08` | `pilot_areas`, `roads`, `road_segments`, `data_quality_metrics` | P0 | Low |
| **MVP-04** | MVP | Street & Segment Detail + Separate Evidence/Freshness | Guest | `S-07` (`/streets/:id`) | `GEO-05`, `GEO-06` | `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `infrastructure_observations`, `user_reports` | P0 | Medium |
| **MVP-05** | MVP | Firebase Google Sign-In + Backend Email OTP + RS256 App JWT | Guest/User | `S-03` (`/auth/*`) | `AUTH-01`..`AUTH-07` | `user_profiles`, `roles`, `user_roles`, `refresh_tokens`, `email_otp_challenges` | P0 | High |
| **MVP-06** | MVP | Draft-First Reporting (`draft` edit/delete), Cloudinary Verified Upload & Submit (`RPT-08`) | User | `S-08` (`/reports/new`) | `RPT-01`, `RPT-04`..`RPT-08` | `user_reports`, `report_media`, `report_status_history` | P0 | High |
| **MVP-07** | MVP | My Reports, History & Explicit Pending Withdrawal (`RPT-09`) | User | `S-09` (`/reports`, `/reports/:id`) | `RPT-02`, `RPT-03`, `RPT-04`, `RPT-05`, `RPT-09` | `user_reports`, `report_media`, `report_status_history` | P1 | Low |
| **MVP-08** | MVP | Profile & Account Deletion | User | `S-10` (`/profile`) | `USR-01`..`USR-03`, `AUTH-06`, `AUTH-07` | `user_profiles`, `refresh_tokens`, `audit_logs` | P1 | Low |
| **MVP-09** | MVP | Lightweight Web Admin Moderation & Operations | Mod/Admin | `apps/admin` | `MOD-01`..`MOD-07`, `ADM-01`..`ADM-04` | `user_reports`, `report_status_history`, `moderation_actions`, `collection_runs`, `data_quality_metrics`, `user_roles`, `audit_logs` | P1 | Medium |
| **MVP-10** | MVP | Offline Banner & Basic Caching | Guest/User | All (`S-01`..`S-12`) | `SYS-01`..`SYS-03` | Local device cache | P1 | Low |
| **MVP-11** | MVP | Persistent In-App Notifications, Opt-In Preferences & FCM Push Delivery | User | `S-11`, `S-12` | `NTF-01`..`NTF-08` | `device_registrations`, `notification_preferences`, `notifications`, `notification_outbox`, `notification_deliveries` | P1 | Medium |
| **MVP-12** | MVP | Brevo Transactional Email API (Sync OTP + Opt-In Report Lifecycle Emails) | System/User | `S-03`, `S-12` | `AUTH-01`..`AUTH-03`, `NTF-07`..`NTF-08` | `email_otp_challenges`, `email_outbox`, `email_daily_usage` | P1 | Medium |

- **Phase 2 (Post-MVP):** Mapillary street-level imagery, TomTom vehicle traffic overlay (never inferred as pedestrian density), offline map tile caching, explicit cross-provider account linking.
- **Future:** AI/CV obstruction detection, social leaderboards, multi-city expansion beyond Chennai.
