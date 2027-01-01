---
name: security-and-quality-testing
description: Execute unit, integration, RBAC, BOLA/IDOR, and E2E validation before marking any milestone complete.
---
# Skill: `security-and-quality-testing`
- **Purpose:** Verify all functional and security requirements in `docs/testing/SECURITY_TEST_MATRIX.md`.
- **When to use:** Every milestone completion gate (especially M4, M11, M13, M15).
- **Commands:**
  - `cd apps\backend; npm test`
  - `cd apps\mobile; flutter test`
  - `cd data-pipeline; pytest -v`
- **Common Mistakes:** Marking a feature done because it builds, without running negative/BOLA/401/403 tests.
