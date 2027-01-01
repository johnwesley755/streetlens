---
name: streetlens-security-privacy
description: Enforce cross-system secret management, privacy, secure logging, and account deletion across StreetLens.
---
# StreetLens Security & Privacy Skill

- **Activation:** Referenced by all skills handling secrets, auth, uploads, or user data.
- **Rules:**
  1. Never log JWTs, OTPs, passwords, or service-account keys.
  2. Never store plain-text OTPs or refresh tokens.
  3. Enforce HTTPS in all non-local environments.
  4. Account deletion must soft-delete `user_profiles`, revoke all refresh tokens, and delete the Firebase Auth user.
- **Related Skills:** `streetlens-jwt-security`, `streetlens-firebase-auth`, `streetlens-cloudinary`.
