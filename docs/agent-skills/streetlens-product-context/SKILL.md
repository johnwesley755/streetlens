---
name: streetlens-product-context
description: Core product context, OMR pilot boundaries, and non-negotiable data honesty rules for StreetLens.
---
# Skill: `streetlens-product-context`
- **Purpose:** Enforce StreetLens product principles across all code and copy.
- **When to use:** Before designing any screen, API, or data transformation.
- **Rules:**
  1. Pilot areas: Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur (OMR, Chennai).
  2. Guest browsing must work without login or GPS.
  3. Never infer pedestrian crowding from vehicle traffic.
  4. Never map missing OSM tags to `absent`; use `unknown` or `not_mapped`.
- **Validation:** Verify UI badges and API enums match `docs/product/PRD.md`.
