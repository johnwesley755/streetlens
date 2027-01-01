---
name: streetlens-springboot-backend
description: Build the StreetLens Java 21 + Spring Boot 3.x modular monolith backend with Maven, Spring Security, JPA, and Flyway.
---
# StreetLens Spring Boot Backend Skill

- **Activation:** When creating or modifying `apps/backend` (controllers, services, repositories, DTOs, entities, security, migrations).
- **Architecture:** Package-by-feature under `com.streetlens.api.<feature>` (`auth`, `users`, `areas`, `streets`, `segments`, `reports`, `moderation`, `media`, `admin`).
- **Standards:**
  1. Java 21 LTS, constructor injection, immutable Java `record` DTOs with Jakarta Bean Validation (`@Valid`).
  2. Centralised `@RestControllerAdvice` returning standard error JSON.
  3. `@Transactional` on service methods; never expose JPA entities directly in controllers.
  4. OpenAPI annotations (`springdoc-openapi`) kept in sync with `docs/api/openapi.yaml`.
- **Workflow:** Inspect code -> Check Flyway migrations -> Implement DTOs -> Repository -> Service -> Controller -> Unit/MockMvc tests -> `mvn test`.
- **Commands (PowerShell):** `cd apps\backend; .\mvnw.cmd test`
- **Related Skills:** `streetlens-jwt-security`, `streetlens-neon-postgres`, `streetlens-api-contract`, `streetlens-testing`.
