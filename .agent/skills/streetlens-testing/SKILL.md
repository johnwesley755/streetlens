---
name: streetlens-testing
description: Define and execute documentation validation (current phase) and cross-stack unit, integration, security, and E2E tests (post-approval).
---
# StreetLens Testing & Validation Skill

## Activation Conditions
Load before declaring any documentation closure, milestone, bug fix, or feature complete.

## Purpose & Scope
Prevent regressions and unverified "trust me" claims by enforcing real automated checks across documentation (now) and all 4 runtime components (after Phase 3 approval).

## Responsibilities
- Current phase: maintain and run `tools/documentation-validation/validate_docs.py` and its mutation unit tests.
- Post-approval: enforce test pyramids across Spring Boot (`.\mvnw.cmd test`), Flutter (`flutter test`), React Web Admin (`npm test`), and Python Pipeline (`pytest -v`).

## Required Files to Read
- `AGENTS.md`
- `docs/testing/TESTING_STRATEGY.md`
- `docs/testing/SECURITY_TEST_MATRIX.md`
- `docs/testing/END_TO_END_SCENARIOS.md`
- `docs/product/ACCEPTANCE_CRITERIA.md`

## Technology & Architecture Rules
- **Documentation validation (active now):** Python `validate_docs.py` + `unittest` mutation suite (zero application dependencies; requires Python 3.11+ repo baseline / 3.9+ syntax, `PyYAML>=6.0.2`, and `shapely>=2.0.6` per `tools/documentation-validation/requirements.txt`). The geometry test uses instance `.intersection()` methods (tested on `shapely 2.0.6` and `2.1.2` with Python `3.13.5`; older versions such as Shapely 1.8.x are untested).
- **Future app test suites (post-approval only):**
  - Backend: JUnit 5, Spring Boot Test, MockMvc, Testcontainers/Neon test DB.
  - Mobile: `flutter test` (unit, widget, Riverpod, GoRouter, Dio interceptor).
  - Admin: `npm test` (React Testing Library / Vitest).
  - Pipeline: `pytest -v` (tag normalization, `shapely.is_valid`, idempotency).

## Workflow
1. Identify the scope (documentation vs post-approval code).
2. Run the exact applicable commands in Windows PowerShell:
   - Docs: `python -m pip install -r tools/documentation-validation/requirements.txt`, then `python tools/documentation-validation/validate_docs.py` and `python -m unittest discover -s tools/documentation-validation -v`
   - Backend (post-approval): `cd apps\backend; .\mvnw.cmd test`
   - Mobile (post-approval): `cd apps\mobile; flutter test`
   - Admin (post-approval): `cd apps\admin; npm test`
   - Pipeline (post-approval): `cd data-pipeline; pytest -v`
3. Record exact observed output and exit codes.
4. Fix any failures before claiming completion.

## Security & Privacy Constraints
- Security regression tests must explicitly cover `SEC-01`..`SEC-22` (RS256-only, BOLA/IDOR `403`, OTP brute-force, refresh reuse, Cloudinary spoofed `publicId`, pending edit `409`, notification/device BOLA, `DEVICE_TOKEN_CONFLICT`, FCM `UNREGISTERED` vs `INVALID_ARGUMENT`, Brevo key/OTP redaction, pessimistic quota reservation, soft-delete/logout cancellation, partial-unique re-registration, permission-granted fanout, concurrent HMAC rotation lock, offline logout `pending_device_cleanup` recovery, and logout delivery-race states without claiming zero in-flight/FCM-accepted pushes).
- Never use real user credentials or production tokens in test fixtures.

## Failure & Edge Cases
- If a tool (e.g., `pytest` or an OpenAPI CLI validator) is unavailable in PATH, report that limitation honestly — never fake a pass.
- Mutation tests must run in isolated `TemporaryDirectory` copies, never mutating the working tree.

## Testing & Validation Requirements
- Never claim application tests passed when no application implementation exists.
- Run validator and mutation tests after the **final** edit in any documentation task.

## Completion Checklist
- [ ] All applicable commands executed after final edit.
- [ ] Actual output reported accurately.
- [ ] Unavailable tools explicitly disclosed.
- [ ] Mutation tests catch intentional contradictions without weakening checks.

## Related Skills
`streetlens-documentation-orchestrator`, `streetlens-springboot-backend`, `streetlens-flutter-mobile`, `streetlens-admin-web`, `streetlens-geospatial-data`.

## Prohibited Actions
- Never fabricate test results or claim `pytest`/`mvnw`/`flutter test` ran when they did not.
- Never weaken assertions merely to make a failing check pass.
