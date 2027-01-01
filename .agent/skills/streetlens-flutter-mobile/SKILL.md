---
name: streetlens-flutter-mobile
description: Build the StreetLens Flutter Material 3 mobile app with Riverpod, GoRouter, Dio, and flutter_map.
---
# StreetLens Flutter Mobile Skill

- **Activation:** When creating or modifying `apps/mobile` screens, widgets, providers, routing, or API clients.
- **Architecture:** Feature-first (`lib/features/<feature>/{data,domain,presentation}`) + `lib/core/{network,auth,theme,routing,storage}`.
- **Mandatory Rules:**
  1. Central Dio `AuthInterceptor` attaches `Authorization: Bearer <ACCESS_TOKEN>` automatically. Screens never build auth headers.
  2. Handle `401` with single-flight refresh token lock (avoid infinite refresh loops); on refresh failure, clear secure storage and route to Guest/Login.
  3. Handle `403`, offline mode, loading, and empty states consistently.
  4. Zero secrets in Flutter; store tokens in `flutter_secure_storage`.
- **Commands (PowerShell):** `cd apps\mobile; flutter test`
- **Related Skills:** `streetlens-firebase-auth`, `streetlens-api-contract`, `streetlens-testing`.
