---
name: flutter-mobile-development
description: Implement Flutter Material 3 screens, Riverpod state, GoRouter navigation, and Dio API integration for StreetLens.
---
# Skill: `flutter-mobile-development`
- **Purpose:** Build `apps/mobile` consistently with `docs/ux/MOBILE_SCREEN_SPECIFICATIONS.md` and `docs/ux/DESIGN_SYSTEM.md`.
- **When to use:** Milestones M5, M6, M9, M10, M11, M12, M14.
- **Procedure:**
  1. Define GoRouter route and auth redirect guard.
  2. Create Riverpod `AsyncNotifier` / `FutureProvider` for API state.
  3. Implement Material 3 UI with `48x48dp` touch targets, semantic labels, and loading/empty/error/offline states.
- **Security:** Never store `SUPABASE_SERVICE_ROLE_KEY` or secrets in Dart code. Use `flutter_secure_storage` for tokens.
- **Validation:** `cd apps\mobile; flutter test`
