---
name: streetlens-documentation-orchestrator
description: Coordinate StreetLens documentation, cross-skill consistency, and specification validation without starting implementation.
---
# StreetLens Documentation Orchestrator Skill

- **Activation:** When auditing, updating, or reconciling StreetLens specifications across product, UX, API, database, security, or data pipeline docs.
- **Procedure:**
  1. Read `AGENTS.md` first and verify current phase status (`Phase 3` remains blocked until product-owner approval).
  2. Route domain updates to the authoritative skill in `.agent/skills/` (never duplicate in `docs/agent-skills/`).
  3. Enforce `docs/api/openapi.yaml` as canonical API contract and `docs/architecture/database-schema-reference.yaml` as canonical schema catalogue.
  4. Run `python tools\documentation-validation\validate_docs.py` and `python -m unittest discover -s tools\documentation-validation -v`.
- **Prohibited:** Starting Flutter, Spring Boot, React, or Python application implementation during documentation phases.
