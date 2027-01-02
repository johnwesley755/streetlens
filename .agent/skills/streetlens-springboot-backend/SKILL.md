---
name: streetlens-springboot-backend
description: Design and build the StreetLens Java 21 + Spring Boot 3.x modular monolith backend with Maven, Spring Security, JPA, and Flyway.
---
# StreetLens Spring Boot Backend Skill

## Activation Conditions
Load when specifying or (after Phase 3 approval) building `apps/backend` controllers, services, repositories, DTOs, entities, security filters, or error handling.

## Purpose & Scope
Maintain a clean, testable Java 21 + Spring Boot 3.x modular monolith implementing `docs/api/openapi.yaml` strictly contract-first.

## Responsibilities
- Package-by-feature modules under `com.streetlens.api.<feature>`: `auth`, `users`, `areas`, `streets`, `segments`, `reports`, `moderation`, `media`, `notifications`, `email`, `admin`, `common`.
- Immutable Java `record` DTOs with Jakarta Bean Validation (`@Valid`).
- Central `@RestControllerAdvice` returning `{ "error": { "code", "message", "details" } }`.

## Required Files to Read
- `AGENTS.md`
- `docs/api/openapi.yaml`
- `docs/api/API_SPECIFICATION.md`
- `docs/api/ADMIN_API_SPECIFICATION.md`
- `docs/architecture/database-schema-reference.yaml`

## Technology & Architecture Rules
- Java 21 LTS, Spring Boot 3.x, Maven Wrapper (`.\mvnw.cmd`), Spring Security, Spring Data JPA, Hibernate (`ddl-auto=validate`), Flyway, `springdoc-openapi`, Firebase Admin SDK (Auth + FCM HTTP v1), Spring `RestClient` for **Brevo Transactional REST API** (`POST https://api.brevo.com/v3/smtp/email`, `api-key` header, `headers.idempotencyKey` 30-min TTL, 3s connect / 5s read timeout).
- Constructor injection only; never expose JPA entities from controllers.
- `@Transactional` on service boundaries; use row-level locking (`SELECT ... FOR UPDATE`) or optimistic `@Version` on report state transitions and refresh-token rotation.
- **Email & OTP:** Bounded synchronous Brevo call for Email OTP (zero OTP in DB/logs/outbox; preserves `202` anti-enumeration & all OTP invariants); `email_outbox` for non-OTP lifecycle emails only; atomic `email_daily_usage` ledger computed via explicitly configured `BREVO_QUOTA_TIMEZONE` (**fail-fast `ZoneId` startup validation**, matching Brevo `Settings > General`, no implicit UTC default) using pessimistic reservations covering **all** sends, reserving OTP headroom (`BREVO_OTP_RESERVED_DAILY`), releasing only on known pre-acceptance rejections, retaining on ambiguous timeouts/`5xx`, ignoring `duplicate_parameter`, and tracking `quota_reserved_date` so same-day retries never double-count (retries across a quota-day boundary reserve the new day). Keep the `300/day` plan limit distinct from API throughput limits.
- **Notifications & Outbox (3-Stage Worker Architecture):** Report transitions atomically insert `notifications`, `notification_outbox`, and opt-in `email_outbox` (zero external HTTP inside the DB transaction; owner `RPT-09` withdrawal sends no notification).
  - *Stage A (`notification_outbox`):* Pure DB expansion using `FOR UPDATE SKIP LOCKED` (no persistent lease columns needed); enforces all 5 push eligibility checks (`account_status=='active'`, `push_enabled==true`, `is_active==true`, **`permission_status=='granted'`**, matching `user_id`); marks `'expanded'` or `'skipped'` inside the same transaction.
  - *Stage B (`notification_deliveries`):* Short lease + fencing UUID `claim_token`; sends FCM HTTP v1 **outside DB tx** (never hold a DB transaction open across external HTTP calls); claimed-but-unsent rows re-check all 5 eligibility rules immediately before calling FCM; deactivates & clears `fcm_token_hash` + `fcm_token_encrypted` **only** on `UNREGISTERED`; inspects `INVALID_ARGUMENT` before modifying device; retries only failed devices with jittered backoff -> `dead_letter`. Acknowledge logout delivery races honestly: **pending** deliveries are skipped; **claimed but not yet sent** re-check and skip; **already-in-flight** external requests may complete; **FCM-accepted** messages cannot be recalled; **future** attempts never intentionally use a revoked registration.
  - *Stage C (`email_outbox`):* Short lease + fencing UUID `claim_token`; sends Brevo outside DB tx with `headers.idempotencyKey` (30-min TTL); at-least-once semantics (do not claim exactly-once).
- **FCM Token Lifecycle & Dual Key Rotation:** Partial unique index on active rows only (`uq_device_reg_active_token_hash`); revocation/logout/soft-delete clears both `fcm_token_hash` and `fcm_token_encrypted`; `hmac_key_version` and `encryption_key_version` rotate independently. During HMAC rotation overlap (`DEVICE_TOKEN_HMAC_KEY_PREVIOUS` set), **both** `POST /notifications/devices` and the background re-key job serialize under `pg_advisory_xact_lock(DEVICE_REG_ROTATION_LOCK_ID)` and check both current + previous key versions (never relying on the partial unique index alone across different key versions); retire previous keys only when zero active rows reference them and a rollout grace period has elapsed.

## Workflow
1. Read `docs/api/openapi.yaml` and `docs/architecture/database-schema-reference.yaml`.
2. Confirm Flyway schema matches entities.
3. Implement DTO records + validation annotations.
4. Implement repository queries (parameterized only).
5. Implement service business logic, ownership checks, state transitions, and status history/audit logging.
6. Implement thin REST controller delegating to service.
7. Add unit + MockMvc + security (`401`/`403`/`409`) tests.
8. Run `cd apps\backend; .\mvnw.cmd test` (only after Phase 3 approval).

## Security & Privacy Constraints
- Resolve roles solely from PostgreSQL `user_roles`; never trust JWT role claims.
- Enforce `user_id = principal.id` on all user-owned resources (`user_reports`, `report_media`).
- Never log JWTs, refresh tokens, OTPs, `BREVO_API_KEY`, encryption keys, FCM registration tokens, private keys, or Cloudinary secrets.
- Soft-delete (`DELETE /users/me`) explicitly revokes devices & wipes `fcm_token_hash` + `fcm_token_encrypted`, resets preferences, purges `notifications`, scrubs `email_outbox.payload_json`, cancels pending jobs, and triggers Firebase Auth deletion **after commit**. Single-device logout (`AUTH-06`) atomically revokes refresh family + optional owned `deviceRegistrationId`; `logout-all` (`AUTH-07`) revokes all refresh families + all active devices + cancels pending deliveries (preserving preferences).

## Failure & Edge Cases
- Concurrent `POST /reports/{id}/submit` vs `PATCH`/`DELETE` -> deterministic `409 Conflict`.
- Concurrent `POST /reports/{id}/withdraw` vs `MOD-03` approve -> row-locked transactional winner; loser gets `409 Conflict`.
- Invalid `ModerationActionRequest` (missing `reason` on reject/flag) -> `400 Bad Request`.

## Testing & Validation Requirements
- Unit tests (JUnit 5), MockMvc controller/security tests, Flyway/Testcontainers (`V1`..`V6`) DB integration tests, mocked Brevo (`idempotencyKey`, `429`, quota reservation, zero OTP persistence), mocked FCM (`UNREGISTERED` vs `INVALID_ARGUMENT`, partial multi-device retry), outbox lease/fencing/rollback tests, and soft-delete cancellation tests.
- Command (post-approval): `cd apps\backend; .\mvnw.cmd test`.

## Completion Checklist
- [ ] Controller matches `docs/api/openapi.yaml` path, method, DTOs, and status codes.
- [ ] `401`, `403`, and `409` verified via tests.
- [ ] Zero JPA entities leaked in JSON responses.
- [ ] Status history and `audit_logs` written where required.

## Related Skills
`streetlens-jwt-security`, `streetlens-firebase-auth`, `streetlens-neon-postgres`, `streetlens-cloudinary`, `streetlens-api-contract`, `streetlens-testing`.

## Prohibited Actions
- Never use Node.js, Express, Fastify, Render hosting, generic `SMTP_*`, Redis/RabbitMQ, Supabase, or microservices for the backend.
- Never run `spring.jpa.hibernate.ddl-auto=update/create` in production.
- Never create `apps/backend` before explicit Phase 3 approval.
