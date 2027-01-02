# StreetLens — Mobile Navigation & User Flows (Phase 2)

## 1. Navigation Architecture (GoRouter)
- **Bottom Navigation Bar (3 Tabs):**
  1. `Explore` (`/explore`)
  2. `Map` (`/map`)
  3. `My Reports` (`/reports`) — redirects to `/auth/login?redirect=/reports` if Guest

```mermaid
flowchart TD
    SPLASH["/splash"] -->|First Launch| WELCOME["/welcome"]
    SPLASH -->|Guest or Valid JWT| EXPLORE["/explore"]
    WELCOME --> PERM["/permissions/location"]
    PERM --> EXPLORE
    EXPLORE --> MAP["/map"]
    EXPLORE --> SEARCH["/search"]
    SEARCH --> STREET["/streets/:id"]
    MAP --> STREET
    MAP -->|Auth Required| REPORT["/reports/new"]
    REPORT --> MYREPORTS["/reports"]
    EXPLORE --> PROFILE["/profile"]
    PROFILE --> NOTIFPREFS["/profile/notifications"]
    EXPLORE --> NOTIFS["/notifications"]
    MYREPORTS --> NOTIFS
    NOTIFS --> REPORTDETAIL["/reports/:id"]
    PROFILE --> AUTH["/auth/login"]
    AUTH --> OTP["/auth/otp-verify"]
```

## 2. Session, Auth & Push Deep-Link Redirects
- `401 Unauthorized` triggers single-flight `POST /api/v1/auth/refresh` in Dio `AuthInterceptor`.
- If refresh fails, tokens and local notification caches are cleared from storage and user is redirected to `/auth/login` with a "Session expired" snackbar.
- Notification bell on `/explore` and `/reports` is hidden for Guests (no forced login or notification permission).
- Tapping a push notification (`getInitialMessage()` / `onMessageOpenedApp`) routes to `/reports/:id` only after verifying an active session (otherwise redirects to `/auth/login?redirect=/reports/:id`).
