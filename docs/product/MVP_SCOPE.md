# StreetLens — MVP Scope

| Feature ID | Category | Description | Role | Screen | API | DB Tables | Priority | Complexity |
|---|---|---|---|---|---|---|---|---|
| **MVP-01** | MVP | Python OSM Baseline Pipeline | System | N/A | N/A | `pilot_areas`, `roads`, `road_segments`, `pedestrian_segments`, `crossings`, `collection_runs` | P0 | Medium |
| **MVP-02** | MVP | Guest Map & Layer Exploration | Guest | `S-06` (`/map`) | `GEO-07` | `road_segments`, `crossings`, `user_reports` | P0 | High |
| **MVP-03** | MVP | Pilot Area & Street Search | Guest | `S-04`, `S-05` | `GEO-01`..`GEO-04` | `pilot_areas`, `roads` | P0 | Low |
| **MVP-04** | MVP | Street & Segment Detail + Freshness | Guest | `S-07` (`/streets/:id`) | `GEO-05`, `GEO-06` | `road_segments`, `pedestrian_segments`, `infrastructure_observations` | P0 | Medium |
| **MVP-05** | MVP | Firebase Google Sign-In + Email OTP + App JWT | Guest/User | `S-03` (`/auth/*`) | `AUTH-01`..`AUTH-06` | `user_profiles`, `user_roles`, `refresh_tokens`, `email_otp_challenges` | P0 | High |
| **MVP-06** | MVP | Draft-First Issue Reporting (`RPT-08`) + Optional Cloudinary Photo | User | `S-08` (`/reports/new`) | `RPT-01`, `RPT-06`, `RPT-07`, `RPT-08` | `user_reports`, `report_media`, `report_status_history` | P0 | High |
| **MVP-07** | MVP | My Reports & Status Tracking | User | `S-09` (`/reports`) | `RPT-02`..`RPT-05` | `user_reports`, `report_status_history` | P1 | Low |
| **MVP-08** | MVP | Profile & Account Deletion | User | `S-10` (`/profile`) | `USR-01`..`USR-03` | `user_profiles`, `refresh_tokens`, `audit_logs` | P1 | Low |
| **MVP-09** | MVP | Lightweight Web Admin Moderation | Mod/Admin | `apps/admin` | `MOD-01`..`MOD-07`, `ADM-01`..`ADM-04` | `moderation_actions`, `audit_logs` | P1 | Medium |
| **MVP-10** | MVP | Offline Banner & Basic Caching | Guest/User | All | `SYS-03` | Local cache | P1 | Low |

- **Phase 2:** Mapillary street-level imagery, TomTom traffic overlay, push notifications, offline map tile caching.
- **Future:** AI/CV obstruction detection, social leaderboards, multi-city expansion beyond Chennai.
