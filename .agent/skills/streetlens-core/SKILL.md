---
name: streetlens-core
description: Core product context, OMR pilot boundaries, and non-negotiable data honesty rules for StreetLens.
---
# StreetLens Core Skill

- **Activation:** Always load when designing or implementing any StreetLens feature, copy, or data model.
- **Product Context:** StreetLens is a mobile-first pedestrian exploration app for OMR, Chennai (Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur).
- **Non-Negotiable Rules:**
  1. Guest browsing (map, search, street details) must work without login or GPS.
  2. Never infer pedestrian crowding from vehicle traffic.
  3. Never treat missing OSM tags as `absent`; use `unknown` or `not_mapped`.
  4. Never promise guaranteed wheelchair accessibility from incomplete tags.
- **Required Files:** `AGENTS.md`, `docs/product/PRD.md`, `docs/architecture/TECH_STACK_AND_AUTH_DECISIONS.md`.
- **Related Skills:** `streetlens-api-contract`, `streetlens-security-privacy`.
