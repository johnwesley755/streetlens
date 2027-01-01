---
name: streetlens-firebase-auth
description: Integrate Firebase Authentication (Google Sign-In) in Flutter/Web Admin and Firebase Admin SDK verification in Spring Boot.
---
# StreetLens Firebase Auth Skill

## Activation Conditions
Load when specifying or (after Phase 3 approval) building Google Sign-In, Firebase ID token exchange (`POST /api/v1/auth/firebase-exchange`), Firebase Admin SDK setup, or account deletion of Firebase identities.

## Purpose & Scope
Handle external Google identity verification via Firebase Authentication **only** for the initial identity exchange into StreetLens's backend-issued RS256 Application JWT.

## Responsibilities
- Flutter/Web Admin: perform Google Sign-In via Firebase Auth SDK and obtain a Firebase ID token.
- Spring Boot: verify Firebase ID token using Firebase Admin SDK, resolve/create `user_profiles` by `firebase_uid`, assign default `user` role in `user_roles`, and issue RS256 Access JWT + opaque Refresh Token.

## Required Files to Read
- `AGENTS.md`
- `docs/architecture/TECH_STACK_AND_AUTH_DECISIONS.md`
- `docs/architecture/AUTHENTICATION_AND_AUTHORIZATION.md`
- `docs/architecture/SECURITY_ARCHITECTURE.md`

## Technology & Architecture Rules
- **Option B (Mandatory):** Firebase ID token is sent **once** to `POST /api/v1/auth/firebase-exchange`; never use it as the normal API bearer token.
- Never use Firebase Firestore/Realtime Database as the application database.
- Never auto-link a Firebase Google account to an existing Email OTP account solely because emails match.

## Workflow
1. Configure Firebase project ID via `FIREBASE_PROJECT_ID` (backend env var).
2. Load service-account credentials in Spring Boot exclusively via `FIREBASE_SERVICE_ACCOUNT_JSON_BASE64`.
3. Call `FirebaseAuth.getInstance().verifyIdToken(idToken, true)` (check revocation).
4. Lookup `user_profiles.firebase_uid`; create profile + `user` role if missing (check `account_status == 'active'`).
5. Issue RS256 Access JWT (`iss=streetlens-api`, `aud=streetlens-api`, `sub=user_profiles.id`) + new `refresh_tokens` family.
6. On logout, sign out of Firebase SDK and call `POST /api/v1/auth/logout`.
7. On account deletion, delete the Firebase Auth user via Admin SDK after soft-deleting `user_profiles`.

## Security & Privacy Constraints
- Never embed Firebase service-account JSON in `apps/mobile`, `apps/admin`, or Git.
- Never log raw Firebase ID tokens or Google OAuth access tokens.
- Never trust Firebase custom claims for StreetLens RBAC.

## Failure & Edge Cases
- Expired, revoked, wrong-project, or malformed Firebase ID token -> `401 Unauthorized` (generic error message).
- Suspended or deleted `user_profiles` -> reject exchange with `403`/`401` and log audit event.
- Email collision with an unlinked Email OTP account (`firebase_uid IS NULL`) -> do **not** silently merge or duplicate `user_profiles.email`; return **`409 Conflict` (`ACCOUNT_EMAIL_CONFLICT`)** prompting Email OTP sign-in. Explicit authenticated linking is Post-MVP.

## Testing & Validation Requirements
- Mock `FirebaseAuth` in Spring Boot unit/MockMvc tests (valid token, expired token, revoked token, suspended user).
- Never commit real Firebase tokens or test account credentials.

## Completion Checklist
- [ ] Firebase ID token exchanged once at `/auth/firebase-exchange`.
- [ ] `user_profiles.id` (UUID), not `firebase_uid`, used as JWT `sub`.
- [ ] Service-account JSON loaded strictly from backend env var.
- [ ] No silent email-based account auto-linking.

## Related Skills
`streetlens-jwt-security`, `streetlens-security-privacy`, `streetlens-flutter-mobile`, `streetlens-springboot-backend`.

## Prohibited Actions
- Never use Firebase ID tokens on regular business endpoints.
- Never store Firebase database records or service-account files in client apps.
