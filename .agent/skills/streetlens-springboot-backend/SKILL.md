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
- Package-by-feature modules under `com.streetlens.api.<feature>`: `auth`, `users`, `areas`, `streets`, `segments`, `reports`, `moderation`, `media`, `admin`, `common`.
- Immutable Java `record` DTOs with Jakarta Bean Validation (`@Valid`).
- Central `@RestControllerAdvice` returning `{ "error": { "code", "message", "details" } }`.

## Required Files to Read
- `AGENTS.md`
- `docs/api/openapi.yaml`
- `docs/api/API_SPECIFICATION.md`
- `docs/api/ADMIN_API_SPECIFICATION.md`
- `docs/architecture/database-schema-reference.yaml`

## Technology & Architecture Rules
- Java 21 LTS, Spring Boot 3.x, Maven Wrapper (`.\mvnw.cmd`), Spring Security, Spring Data JPA, Hibernate (`ddl-auto=validate`), Flyway, `springdoc-openapi`, Firebase Admin SDK.
- Constructor injection only; never expose JPA entities from controllers.
- `@Transactional` on service boundaries; use row-level locking (`SELECT ... FOR UPDATE`) or optimistic `@Version` on report state transitions and refresh-token rotation.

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
- Never log JWTs, refresh tokens, OTPs, SMTP passwords, private keys, or Cloudinary secrets.

## Failure & Edge Cases
- Concurrent `POST /reports/{id}/submit` vs `PATCH`/`DELETE` -> deterministic `409 Conflict`.
- Concurrent `POST /reports/{id}/withdraw` vs `MOD-03` approve -> row-locked transactional winner; loser gets `409 Conflict`.
- Invalid `ModerationActionRequest` (missing `reason` on reject/flag) -> `400 Bad Request`.

## Testing & Validation Requirements
- Unit tests (JUnit 5), MockMvc controller/security tests, Flyway/Testcontainers DB integration tests.
- Command (post-approval): `cd apps\backend; .\mvnw.cmd test`.

## Completion Checklist
- [ ] Controller matches `docs/api/openapi.yaml` path, method, DTOs, and status codes.
- [ ] `401`, `403`, and `409` verified via tests.
- [ ] Zero JPA entities leaked in JSON responses.
- [ ] Status history and `audit_logs` written where required.

## Related Skills
`streetlens-jwt-security`, `streetlens-firebase-auth`, `streetlens-neon-postgres`, `streetlens-cloudinary`, `streetlens-api-contract`, `streetlens-testing`.

## Prohibited Actions
- Never use Node.js, Express, Fastify, Supabase, or microservices for the backend.
- Never run `spring.jpa.hibernate.ddl-auto=update/create` in production.
- Never create `apps/backend` before explicit Phase 3 approval.
