---
name: streetlens-flutter-mobile
description: Design and build the StreetLens Flutter Material 3 mobile app with Riverpod, GoRouter, Dio, flutter_map, and flutter_secure_storage.
---
# StreetLens Flutter Mobile Skill

## Activation Conditions
Load when specifying or (after Phase 3 approval) building `apps/mobile` screens (`S-01`..`S-12`), widgets, Riverpod providers, GoRouter routes, Dio clients, FCM push handling, or local caching.

## Purpose & Scope
Deliver a genuine, native, outdoor-legible Android-first (iOS-compatible) Flutter application matching `docs/ux/MOBILE_SCREEN_SPECIFICATIONS.md` and `docs/ux/DESIGN_SYSTEM.md`.

## Responsibilities
- Feature-first layout: `lib/features/{auth,explore,map,streets,reports,profile}/{data,domain,presentation}` + `lib/core/{network,auth,theme,routing,storage,cache}`.
- Central Dio `AuthInterceptor` attaching `Authorization: Bearer <ACCESS_TOKEN>` automatically with single-flight `Completer<void>` refresh lock on `401`.
- Separate visual badges for evidence status (`present`, `absent`, `unknown`, `not_mapped`, `conflicting`) and freshness (`current`, `aging`, `stale`, `unknown`).

## Required Files to Read
- `AGENTS.md`
- `docs/ux/MOBILE_SCREEN_SPECIFICATIONS.md`
- `docs/ux/NAVIGATION_AND_FLOWS.md`
- `docs/ux/DESIGN_SYSTEM.md`
- `docs/api/openapi.yaml`

## Technology & Architecture Rules
- Flutter, Dart, Material 3, Riverpod, GoRouter, Dio, `flutter_map` (with `"© OpenStreetMap contributors"` attribution), `flutter_secure_storage`, `firebase_auth`, `google_sign_in`, `firebase_messaging`, `flutter_local_notifications`.
- **FCM & Notifications UX (`S-11`, `S-12`):** Contextual Android 13+ (`POST_NOTIFICATIONS`) and iOS/APNs permission prompt **only** on opt-in (`pushEnabled` defaults `false`; bell hidden for Guests). Use notification + minimal `data` payload (`notificationId`, `eventType`, `reportId`) for system-managed background/terminated display (zero duplicate local notifications); show one local notification on foreground `onMessage`; route `getInitialMessage()` / `onMessageOpenedApp` taps to `/reports/:id` through the GoRouter auth guard. Sync OS `permissionStatus` (`granted | denied | unknown`) via `POST /notifications/devices` (`NTF-01`) on opt-in response, app resume (`AppLifecycleState.resumed`), and `onTokenRefresh` (only `granted` devices receive pushes; `S-11` history remains accessible regardless). Handle `409 DEVICE_TOKEN_CONFLICT`. Single-device logout passes `deviceRegistrationId` to `POST /auth/logout` and calls `FirebaseMessaging.instance.deleteToken()` (wrapped in `try/catch`; requires network, throws offline without auto-queuing) after `204` confirmation. Never claim remote revocation without `204`, and never claim an absolute zero-push guarantee after logout (in-flight requests and FCM-accepted messages cannot be recalled; future attempts never intentionally use the revoked registration): on offline/failed logout, persist non-secret `pending_device_cleanup`, wipe secure tokens and local notification cache immediately, suppress foreground local display while signed out/pending cleanup, retry `deleteToken()` on reconnect, and run `deleteToken()` + fresh `getToken()` before a new account registers.
- No API calls or auth logic inside widget `build()` methods.
- Guest browsing (`S-04`..`S-07`) must work without login or GPS using `GEO-08` (`GET /api/v1/areas/{slug}/streets`).

## Workflow
1. Read target screen spec (`S-01`..`S-12`) and OpenAPI DTOs.
2. Add typed data models + repository methods consuming central Dio client.
3. Add Riverpod `AsyncNotifier` / `FutureProvider` managing loading/data/error/offline states.
4. Build accessible Material 3 UI (`>= 48x48dp` targets, WCAG AA contrast, `Semantics` labels, 200% font scale).
5. Wire GoRouter routes and auth redirect guards.
6. Implement widget + interceptor tests and run `cd apps\mobile; flutter test` (post-approval).

## Security & Privacy Constraints
- Store RS256 Access JWT and opaque Refresh Token solely in `flutter_secure_storage`.
- Zero secrets in Flutter (no Firebase service account, RSA private key, `OTP_HMAC_SECRET`, `BREVO_API_KEY`, encryption keys, Neon DB URL, or `CLOUDINARY_API_SECRET`).
- Never send Firebase ID token on regular business API calls.

## Failure & Edge Cases
- Concurrent `401` responses must trigger **one** `POST /api/v1/auth/refresh` (no infinite loop).
- Refresh failure clears secure storage, shows "Session expired", and redirects to `/auth/login`.
- `S-08` partial Cloudinary photo upload failure must preserve the `draft` and allow per-photo retry.
- `S-09` must disable editing/draft deletion when `status == 'pending'`, showing explicit Withdraw (`RPT-09`) instead.

## Testing & Validation Requirements
- Widget tests for loading/empty/error/offline states, GoRouter guest redirects, Dio `AuthInterceptor` single-flight refresh tests.
- Command (post-approval): `cd apps\mobile; flutter test`.

## Completion Checklist
- [ ] All UI fields map 1:1 to `docs/api/openapi.yaml` (e.g., `S-07` uses `approvedReports[]`).
- [ ] `S-08` calls `POST /reports/{id}/submit` explicitly after `draft` + optional media.
- [ ] `S-09` uses `ReportDetailResponse` for `GET /reports/{id}` and `POST /reports/{id}/withdraw` for `pending` reports.
- [ ] `S-07` handles nullable `observedAt` (`freshnessState == 'unknown'`) and never labels `sourceModifiedAt` as field verification.
- [ ] Zero secrets in Dart code or assets.

## Related Skills
`streetlens-firebase-auth`, `streetlens-api-contract`, `streetlens-cloudinary`, `streetlens-testing`.

## Prohibited Actions
- Never construct `Authorization` headers manually inside screens.
- Never require GPS or login for guest exploration.
- Never create `apps/mobile` before explicit Phase 3 approval.
