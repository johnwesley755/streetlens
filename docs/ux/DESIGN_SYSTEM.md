# StreetLens — UI/UX Design System

## 1. Brand & Visual Direction
Clean, high-contrast, outdoor-legible Material 3 design system tailored for map-centric pedestrian exploration.

## 2. Colour Palette (Light Theme — MVP)
- **Primary:** `#0D6EFD` (Street Blue — primary actions, active tabs)
- **On Primary:** `#FFFFFF`
- **Surface / Background:** `#F8FAFC` (Slate 50) / `#FFFFFF` (Cards & Bottom Sheets)
- **Text Primary:** `#0F172A` (Slate 900)
- **Text Secondary:** `#475569` (Slate 600)
- **Semantic Status Colours (Infrastructure & Reports):**
  - `Present`: `#16A34A` (Green 600)
  - `Absent`: `#DC2626` (Red 600)
  - `Unknown / Not Mapped`: `#64748B` (Slate 500)
  - `Conflicting / Warning`: `#D97706` (Amber 600)
  - `Freshness (Current / Aging / Stale)`: Separate subtle text/chip indicator with observation date
  - `Obstruction Report`: `#EA580C` (Orange 600)

## 3. Typography, Spacing & Accessibility
- **Font:** `Inter` / `Roboto` (Material 3 scale: Headline 22sp SemiBold, Title 16sp SemiBold, Body 14sp Regular, Label 12sp Medium).
- **Spacing Scale:** `4, 8, 12, 16, 24, 32` dp.
- **Border Radius:** Cards `12dp`, Buttons `10dp`, Bottom Sheets `20dp` top corners.
- **Accessibility:** Minimum `48x48dp` touch targets, WCAG AA contrast (>= 4.5:1), semantic `Semantics(label: ...)` on all map controls and status badges, text scaling up to 200%.
