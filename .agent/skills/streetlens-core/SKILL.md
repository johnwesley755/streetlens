---
name: streetlens-core
description: Core product context, 5 OMR pilot boundaries, data honesty rules, and Phase 3 approval gate for StreetLens.
---
# StreetLens Core Skill

## Activation Conditions
Load before designing, modifying, or reviewing any StreetLens feature, specification, copy, data model, or test.

## Purpose & Scope
Keep every StreetLens decision anchored to the product vision, MVP boundaries, data honesty rules, and current Phase 3 approval gate.

## Responsibilities
- Enforce the 5 OMR pilot boundaries: Perungudi, Kandhanchavadi, Thoraipakkam, Sholinganallur, Navalur (Chennai, Tamil Nadu, India).
- Protect guest-first exploration (no mandatory login or GPS).
- Protect strict separation between evidence status (`present`, `absent`, `unknown`, `not_mapped`, `conflicting`) and freshness (`current`, `aging`, `stale`, `unknown`).

## Required Files to Read
- `AGENTS.md`
- `docs/product/PRD.md`
- `docs/product/MVP_SCOPE.md`
- `docs/product/USER_JOURNEYS.md`
- `docs/product/ACCEPTANCE_CRITERIA.md`

## Technology & Architecture Rules
- Mandatory stack: Flutter + Java 21 / Spring Boot 3.x modular monolith (OCI Always Free A1 candidate; Render rejected) + Neon PostgreSQL / PostGIS (`EPSG:4326`, incl. persistent notifications) + Firebase Google Sign-In & FCM HTTP v1 + Brevo Transactional API (Email OTP & opt-in lifecycle emails) + RS256 App JWT + Cloudinary + Python 3.11+ pipeline + React/Vite/TS Web Admin.
- Phase 3 implementation is **BLOCKED** pending explicit product-owner approval.

## Workflow
1. Read `AGENTS.md` and check Phase 3 approval status.
2. Verify the requested change falls inside `docs/product/MVP_SCOPE.md`.
3. Check for impact on guest browsing, data honesty, report state machine (`draft` -> `pending` -> `approved`/`rejected`/`flagged`/`resolved`/`expired`/`withdrawn`), and freshness separation.
4. Route technical implementation details to the appropriate domain skill.

## Security & Privacy Constraints
- Never bypass server-side authorization or introduce secrets into client specs or UI mockups.
- Guests browse freely without login, GPS, or notification permission prompts.
- Never conflate user-contributed reports (non-exclusive platform license) with OSM data (ODbL 1.0).

## Failure & Edge Cases
- Missing OSM tags must surface as `unknown` or `not_mapped`, never `absent`.
- Null `observed_at` timestamps must display freshness as `unknown`, never `current`.
- Out-of-pilot coordinates must produce explicit out-of-area feedback, not empty crashes.

## Testing & Validation Requirements
- Documentation phase: `python -m pip install -r tools/documentation-validation/requirements.txt`, then `python tools/documentation-validation/validate_docs.py`.
- Verify every requirement maps cleanly in `docs/product/REQUIREMENT_TRACEABILITY_MATRIX.md`.

## Completion Checklist
- [ ] All 5 OMR pilot areas respected.
- [ ] Guest-first & no-GPS rules preserved.
- [ ] Evidence status and freshness kept separate.
- [ ] No vehicle-traffic-as-crowding inference or guaranteed wheelchair claims.

## Related Skills
`streetlens-documentation-orchestrator`, `streetlens-api-contract`, `streetlens-geospatial-data`, `streetlens-security-privacy`.

## Prohibited Actions
- Never authorize or start Phase 3 implementation without explicit product-owner approval.
- Never infer pedestrian crowding from vehicle traffic or treat missing tags as `absent`.
