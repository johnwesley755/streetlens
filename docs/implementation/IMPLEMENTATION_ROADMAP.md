# StreetLens — Implementation Roadmap (Phase 2)

1. **M1:** Architecture & Specification Approval (Documentation and agent-skills phase awaiting closure sign-off — **Phase 3 remains BLOCKED pending explicit product-owner approval; no implementation has started**)
2. **M2:** Repository & Dev Environment (`.env.example`, Docker/Neon connection)
3. **M3:** Neon Database & PostGIS Verification
4. **M4:** Spring Boot 3.x Foundation (`apps/backend`, `/health`, `/ready`, `/config`)
5. **M5:** Flyway Migrations (Geographic, Auth, Reporting, Audit tables)
6. **M6:** Firebase Admin SDK Integration (`/auth/firebase-exchange`)
7. **M7:** Email OTP Registration (`/auth/otp/request`, `/verify`, `/resend`)
8. **M8:** Application JWT & Refresh Token Rotation (`/auth/refresh`, `/logout`)
9. **M9:** Flutter Foundation (Material 3, Riverpod, GoRouter, Dio)
10. **M10:** Firebase Google Sign-In in Flutter
11. **M11:** Central Dio `AuthInterceptor` & Single-Flight Refresh
12. **M12:** Guest Browsing (Splash, Welcome, Permissions, Area Selection)
13. **M13:** Python OSM Data Collector (`osmnx`, `geopandas`, `shapely`)
14. **M14:** Geographic Database Import (`collection_runs`, `data_quality_metrics`)
15. **M15:** Explore & Search (`/areas`, `/streets/search`, `/streets/nearby`)
16. **M16:** Map & Street Detail (`/map/geojson`, `/streets/:id`)
17. **M17:** Report Submission (`/reports`)
18. **M18:** Cloudinary Signed Media Upload (`/reports/:id/media/sign`, `/media`)
19. **M19:** User Reports & Profile (`/reports/mine`, `/users/me`)
20. **M20:** Admin Moderation (`apps/admin`, `/moderation/*`, `/admin/*`)
21. **M21:** Offline Handling & Caching
22. **M22:** Security Testing (`SEC-01`..`SEC-13`)
23. **M23:** Deployment & Monitoring
