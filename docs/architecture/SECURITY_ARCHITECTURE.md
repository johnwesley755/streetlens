# StreetLens — Security Architecture

## 1. Core Security Principles
1. **Zero Secrets in Mobile:** Flutter binary only contains public `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `API_BASE_URL`. Never embed `SUPABASE_SERVICE_ROLE_KEY` or database credentials.
2. **Server-Side JWT Verification:** Fastify verifies every protected request's `Authorization: Bearer <token>` against Supabase JWKS/JWT secret.
3. **BOLA/IDOR Prevention:** Every user-owned resource (`user_reports`, `report_media`) enforces `WHERE id = $1 AND user_id = $2` (unless caller has `moderator` or `admin` role).
4. **Input Validation & Size Limits:** Strict Zod/TypeBox schemas on all params, query, and body. Max JSON body 1MB; max file upload 5MB (`image/jpeg`, `image/png`, `image/webp` only, magic-byte verified).
5. **Rate Limiting:** Global 100 req/min per IP; Auth/Report creation 10 req/min per user/IP.
6. **Audit Logging:** All moderation actions, role changes, and admin operations write immutable rows to `audit_logs`.
