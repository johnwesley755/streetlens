# StreetLens — Data Flow & Integration

## 1. Google Sign-In Flow
`Flutter` -> `Firebase Auth (Google)` -> `Firebase ID Token` -> `POST /api/v1/auth/firebase-exchange` -> `Spring Boot (Firebase Admin SDK)` -> `Access JWT + Refresh Token` -> `flutter_secure_storage`.

## 2. Email OTP Flow
`Flutter` -> `POST /api/v1/auth/otp/request` -> `Spring Boot (SMTP)` -> `User enters 6-digit OTP` -> `POST /api/v1/auth/otp/verify` -> `Access JWT + Refresh Token`.

## 3. Cloudinary Signed Upload Flow
`Flutter` -> `POST /api/v1/reports` -> `POST /api/v1/reports/:id/media/sign` -> `Spring Boot (verifies ownership, signs params)` -> `Flutter uploads directly to Cloudinary` -> `POST /api/v1/reports/:id/media` (saves `cloudinary_public_id` + `secure_url`).
