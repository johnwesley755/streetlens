---
name: streetlens-firebase-auth
description: Integrate Firebase Authentication (Google Sign-In) in Flutter and Firebase Admin SDK in Spring Boot.
---
# StreetLens Firebase Auth Skill

- **Activation:** When implementing Google Sign-In in Flutter or Firebase ID token verification in Spring Boot.
- **Flow (Option B):**
  1. Flutter signs in with `firebase_auth` + `google_sign_in` and obtains a Firebase ID token.
  2. Flutter sends the Firebase ID token *once* to `POST /api/v1/auth/firebase-exchange`.
  3. Spring Boot verifies it via `FirebaseAuth.getInstance().verifyIdToken(idToken)`, upserts `user_profiles`, and issues StreetLens Access JWT + Refresh Token.
- **Security:** Never place Firebase service-account JSON in `apps/mobile`. Load it in `apps/backend` via `FIREBASE_SERVICE_ACCOUNT_JSON_BASE64`.
- **Related Skills:** `streetlens-jwt-security`, `streetlens-security-privacy`.
