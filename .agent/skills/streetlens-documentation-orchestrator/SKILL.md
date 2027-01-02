---
name: streetlens-documentation-orchestrator
description: Coordinate StreetLens documentation, cross-skill consistency, contradiction detection, and validation without starting Phase 3 implementation.
---
# StreetLens Documentation Orchestrator Skill

## Activation Conditions
Load whenever auditing, updating, reconciling, or validating multiple StreetLens documentation files, OpenAPI specs, database catalogues, or agent skills.

## Purpose & Scope
Keep all StreetLens documentation, contracts, and the 13 authoritative skills in `.agent/skills/` completely consistent while enforcing the Phase 3 product-owner approval gate.

## Responsibilities
- Read `AGENTS.md` first and verify current approval status (**Phase 3 is BLOCKED** unless explicitly approved by the product owner).
- Route domain-specific changes to the relevant authoritative skill(s) listed in `docs/architecture/AGENT_SKILL_INDEX.md`.
- Detect and eliminate cross-document contradictions (e.g., JWT algorithm, audience, OTP hashing, report state machine, `StreetDetailResponse` vs `S-07`, evidence vs freshness, `RPT-08`/`RPT-09`, Brevo replacing `SMTP_*`, OCI candidate excluding Render, FCM/notification schema `V6` parity, and `S-11`/`S-12` UX alignment).
- Require synchronized updates across product scope, OpenAPI, DB schema YAML, DB design, architecture, UX, testing, environment setup, all affected `.agent/skills/`, and validation scripts/tests — never permit duplicate sources of truth.
- Produce one consolidated closure report with exact command outputs.

## Required Files to Read
- `AGENTS.md`
- `docs/architecture/AGENT_SKILL_INDEX.md`
- `docs/product/PRD.md`
- `docs/api/openapi.yaml`
- `docs/architecture/database-schema-reference.yaml`
- `tools/documentation-validation/validate_docs.py`

## Technology & Architecture Rules
- Canonical sources of truth:
  - API: `docs/api/openapi.yaml`
  - Database: `docs/architecture/database-schema-reference.yaml`
  - Auth & Stack: `docs/architecture/TECH_STACK_AND_AUTH_DECISIONS.md`
  - Skills: `.agent/skills/` (sole authoritative skill directory — never duplicate under `docs/agent-skills/`).
- Preserve historical completion reports as historical records rather than rewriting history.

## Workflow
1. Inspect `git log`, `git status`, and actual file contents (never trust old reports blindly).
2. Read `AGENTS.md` and confirm Phase 3 approval status.
3. Build a cross-document gap list across product, UX, API, database, security, data pipeline, testing, and skills.
4. Resolve contradictions at the authoritative source first, then propagate to dependent specs.
5. Strengthen `tools/documentation-validation/validate_docs.py` and mutation tests in `test_validate_docs.py`.
6. Execute `python -m pip install -r tools/documentation-validation/requirements.txt`, then `python tools/documentation-validation/validate_docs.py` and `python -m unittest discover -s tools/documentation-validation -v`.
7. Inspect final `git diff` to confirm zero application code was added.
8. Emit a single consolidated report with honest verification results and remaining external checks.

## Security & Privacy Constraints
- Never add real credentials, API keys, or tokens while updating docs or `.env.example`.
- Ensure RS256-only, `aud=streetlens-api`, HMAC-SHA-256 OTP, PostgreSQL `user_roles`, and Cloudinary server-side verification remain intact across every doc.

## Failure & Edge Cases
- Conflicting statements between two docs -> resolve against the authoritative source listed in `AGENTS.md`, never leave both active.
- Unavailable external validator (e.g., Redocly CLI or `pytest`) -> disclose explicitly without fabricating results.

## Testing & Validation Requirements
- `python -m pip install -r tools/documentation-validation/requirements.txt` (prerequisites).
- `python tools/documentation-validation/validate_docs.py` (must exit `0`).
- `python -m unittest discover -s tools/documentation-validation -v` (must pass all clean + mutation tests).

## Completion Checklist
- [ ] All 13 skills in `.agent/skills/` complete and consistent.
- [ ] Zero duplicate executable skills under `docs/agent-skills/`.
- [ ] OpenAPI and database YAML parse cleanly with all references resolving.
- [ ] Validator + mutation tests executed and passing.
- [ ] Phase 3 confirmed BLOCKED pending product-owner approval.

## Related Skills
`streetlens-core`, `streetlens-api-contract`, `streetlens-testing`, and all domain skills in `.agent/skills/`.

## Prohibited Actions
- Never authorize Phase 3 implementation on your own.
- Never start Flutter, Spring Boot, React, or Python application coding.
- Never create unnecessary numbered mini-phases or duplicate skill directories.
