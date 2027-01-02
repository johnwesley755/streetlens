# StreetLens — Agent Skill Index

Load the appropriate skill(s) from `.agent/skills/<name>/SKILL.md` before starting any task:

| Task Type | Primary Skill | Supporting Skills |
|---|---|---|
| Product rules, OMR scope, data honesty | `streetlens-core` | — |
| Spring Boot APIs, services, JPA, Brevo email, outbox workers | `streetlens-springboot-backend` | `streetlens-api-contract`, `streetlens-jwt-security`, `streetlens-firebase-auth` |
| Flutter UI, Riverpod, GoRouter, Dio, FCM & notifications UX | `streetlens-flutter-mobile` | `streetlens-api-contract`, `streetlens-firebase-auth` |
| Google Sign-In, Firebase Admin SDK & FCM HTTP v1 | `streetlens-firebase-auth` | `streetlens-jwt-security`, `streetlens-security-privacy` |
| JWT, RBAC, ownership, BOLA prevention | `streetlens-jwt-security` | `streetlens-security-privacy` |
| Neon Postgres, PostGIS, Flyway (`V1`..`V6`), notification schema | `streetlens-neon-postgres` | `streetlens-geospatial-data` |
| Issue report photo uploads | `streetlens-cloudinary` | `streetlens-security-privacy` |
| OpenAPI & DTO contract-first work | `streetlens-api-contract` | `streetlens-springboot-backend` |
| Python OSM/Overpass pipeline | `streetlens-geospatial-data` | `streetlens-neon-postgres` |
| Secrets, privacy, logging, deletion | `streetlens-security-privacy` | — |
| Unit, integration, security, E2E tests | `streetlens-testing` | All domain skills |
| Web Admin (React + Vite + TypeScript) | `streetlens-admin-web` | `streetlens-api-contract`, `streetlens-jwt-security` |
| Documentation & Cross-Skill Consistency | `streetlens-documentation-orchestrator` | `streetlens-core`, `streetlens-api-contract` |
