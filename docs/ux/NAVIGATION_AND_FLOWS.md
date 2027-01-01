# StreetLens — Mobile Navigation & User Flows

## 1. Navigation Architecture (GoRouter)
- **Bottom Navigation Bar (3 Tabs):**
  1. `Explore` (`/explore`) — Home, Area Selector, Search, Nearby Streets
  2. `Map` (`/map`) — Interactive OMR Map & Layer Controls
  3. `My Reports` (`/reports`) — User's submitted reports (prompts login if Guest)
  *(Profile `/profile` accessible from top-right avatar on Explore/My Reports)*

```mermaid
flowchart TD
    SPLASH["/splash"] -->|Guest or Valid Session| EXPLORE["/explore"]
    SPLASH -->|First Launch| WELCOME["/welcome"]
    WELCOME --> PERM["/permissions/location"]
    PERM --> EXPLORE
    EXPLORE --> MAP["/map"]
    EXPLORE --> SEARCH["/search"]
    SEARCH --> STREET["/streets/:id"]
    MAP --> STREET
    MAP -->|Auth Required| REPORT["/reports/new"]
    REPORT --> MYREPORTS["/reports"]
    EXPLORE --> PROFILE["/profile"]
    PROFILE --> AUTH["/auth/login"]
```

## 2. Auth & Guest Rules
- Guests can access `/explore`, `/map`, `/search`, `/streets/:id`, `/areas/:slug`.
- Tapping `/reports/new`, `/reports`, or `/profile/edit` as a Guest redirects to `/auth/login?redirect=...`.
- Session expiry triggers a non-blocking snackbar + redirect to `/auth/login`.
