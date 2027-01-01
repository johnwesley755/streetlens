---
name: streetlens-testing
description: Run and verify automated unit, integration, security, and E2E tests across Flutter, Spring Boot, and Python.
---
# StreetLens Testing & Validation Skill

- **Activation:** Before marking any milestone or feature complete.
- **Commands (PowerShell):**
  - Spring Boot: `cd apps\backend; .\mvnw.cmd test`
  - Flutter: `cd apps\mobile; flutter test`
  - Python Pipeline: `cd data-pipeline; pytest -v`
- **Mandatory Security Checks:** Verify `401` on missing/expired JWT, `403` on BOLA/IDOR and role escalation, and `400`/`415` on invalid uploads.
- **Rule:** Never report a test as passing without running it after the final edit.
