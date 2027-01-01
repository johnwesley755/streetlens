# StreetLens — Authentication & Authorization

## 1. Authentication Flow (Supabase Auth)
- **Registration / Login / Password Reset / Email Verification:** Handled directly by `supabase_flutter` SDK against Supabase Auth.
- **Session Storage:** `flutter_secure_storage` (Android Keystore / iOS Keychain).
- **Token Refresh:** Handled automatically by `supabase_flutter`; on refresh failure, app clears session and transitions to Guest mode with a "Session Expired" prompt.

## 2. Role-Based Access Control (RBAC)
Roles are stored in PostgreSQL (`roles` and `user_roles`), **never** read from client-editable Supabase `user_metadata`.

| Permission | Guest | Registered User | Moderator | Administrator |
|---|---|---|---|---|
| Browse areas, map, streets | Yes | Yes | Yes | Yes |
| View approved reports | Yes | Yes | Yes | Yes |
| Submit / edit / withdraw own report | No | Yes | Yes | Yes |
| Upload report media | No | Yes | Yes | Yes |
| View own profile / delete account | No | Yes | Yes | Yes |
| View moderation queue & approve/reject | No | No | Yes | Yes |
| Manage pilot areas, sources, roles, audit logs | No | No | No | Yes |
