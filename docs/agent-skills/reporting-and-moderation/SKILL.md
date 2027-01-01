---
name: reporting-and-moderation
description: Implement issue reporting, 5MB photo upload, duplicate checks, and web admin moderation workflows.
---
# Skill: `reporting-and-moderation`
- **Purpose:** Build `POST /api/v1/reports`, media upload, and `apps/admin` moderation queue.
- **When to use:** Milestones M11, M12, M13.
- **Procedure:**
  1. Validate category enum, description (10–500 chars), and OMR bounding box.
  2. Check 50m / 24h duplicate reports and return warning if found.
  3. Validate uploaded media magic bytes (`JPEG`, `PNG`, `WebP`, max 5MB, max 3 per report).
  4. Enforce `pending -> approved/rejected/flagged` transitions and write `audit_logs`.
- **Validation:** Run BOLA, upload, and moderation integration tests (`npm test`).
