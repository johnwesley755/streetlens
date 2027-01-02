# StreetLens — Deployment & Operations

**Status:** Design specification only (no cloud resources provisioned; **Phase 3 BLOCKED**).  
**Provider Limits Checked:** `2027-01-02` *(re-verify before provisioning)*.

## 1. Recommended Zero-Recurring-Cost Infrastructure Candidates
- **Database:** **Neon PostgreSQL + PostGIS** (`ap-southeast-1` Singapore; Free: `1 GB`, `100 CU-hr/mo`, `5 GB` egress, 5-min idle sleep, 6h restore; PostGIS supported on Free; `NEEDS VERIFICATION` for target versions & Launch PAYG budget).
- **Backend API (`apps/backend`, Java 21 + Spring Boot 3.x ARM64):**
  - **Preferred zero-recurring-cost candidate:** **Oracle Cloud Infrastructure (OCI) Always Free Ampere A1 (`VM.Standard.A1.Flex`)**, **`ap-hyderabad-1`** as preferred home region (both `ap-hyderabad-1` and `ap-mumbai-1` are 1 AD / 3 Fault Domains; home region is immutable after signup; **actual Chennai RTT requires real post-provisioning measurement — not assumed**).
  - **Tenancy-wide Always Free pool (`docs.oracle.com`, `2027-01-02`):** `1,500 OCPU-hours` + `9,000 GB-hours`/mo (`2 OCPUs / 12 GB RAM` continuous total), `200 GB` combined boot/block storage, `10 TB/mo` outbound bandwidth.
  - **Honest limitations:** Requires payment-card verification (`$1` signup authorization hold; separate `$100` hold on optional PAYG upgrade). No Always Free SLA or guaranteed A1 capacity (*"Out of host capacity"* is common in India; upgrading to PAYG accesses broader pools while keeping Always Free resources at `$0` if strictly capped, but **does not guarantee capacity**). **7-day idle reclamation** applies when P95 CPU `< 20%` AND network `< 20%` AND memory `< 20%` (A1) — **never run artificial traffic, CPU burners, or memory bloat to evade reclamation.**
  - **Paid alternative (only if OCI is unavailable):** Fly.io (`sin`, `shared-cpu-1x` + `1 GB RAM` = `$8.50/mo` list at `1.269×` × `$6.70` US East, pre-GST/egress; card required; verify pricing before selecting). **Render is rejected** (inactivity sleep) and is not recommended.
- **Transactional Email:** **Brevo Transactional REST API** (`POST https://api.brevo.com/v3/smtp/email`; Free: `300 emails/day`, resets daily in the **account's configured `Settings > General` timezone** — supply explicitly via `BREVO_QUOTA_TIMEZONE`, fail-fast validated at Spring Boot startup with **no implicit UTC default**; overflow retry queue up to `1,000` for `72h`; separate API throughput `1,000 RPS / 3.6M RPH`, no card). Requires an **owned, authenticated sending domain** (account-generated Brevo TXT, DKIM, DMARC) before production email launch; registrar pricing/renewal must be checked before purchase. A free dynamic API subdomain is **not** suitable for Brevo domain authentication.
- **Auth & Push:** Existing **Firebase project** (Google Sign-In `50k MAU/mo` free on standard Auth + **FCM HTTP v1** `$0`, default `600,000 msg/min` project quota, `240/min` & `5,000/hr` per Android device).
- **Media Storage:** **Cloudinary** (Free: `25 credits/mo`, `10 MB` max image, `500` Admin API req/hr; note Plus jump `$89–$99/mo` once > 25 credits).
- **Web Admin (`apps/admin`):** **Cloudflare Pages Free** (unlimited static bandwidth, `500 builds/mo`, `100` custom domains/project, HTTPS). Avoid Vercel Hobby for commercial use.
- **Python Data Pipeline:** **GitHub Actions** scheduled cron (public unlimited / private `2,000 min/mo` Linux; note 60-day idle auto-disable).
- **Monitoring:** Sentry (free tier `NEEDS VERIFICATION`) + Spring Boot structured JSON logs + external uptime check on `/api/v1/health`.

## 2. OCI ARM64 Container & Hardening Blueprint (NOT Provisioned)
- **Container:** Multi-stage Docker build (`maven:3.9-eclipse-temurin-21` -> `eclipse-temurin:21-jre-jammy`, native `linux/arm64`), `restart: unless-stopped`, `mem_limit: 4g` (or `2g` on 6 GB VM), `-XX:MaxRAMPercentage=70.0 -XX:+ExitOnOutOfMemoryError`, `/api/v1/health` + `/api/v1/ready` healthchecks, JSON log rotation (`max-size: 10m`, `max-file: 5`).
- **Reverse Proxy & TLS:** `caddy:2-alpine` (`linux/arm64`) terminating HTTPS (`80`/`443` -> `app:8080`). Keep **Neon external** — do **not** install PostgreSQL on the VM.
- **OS Hardening:** Ubuntu 24.04 LTS or Oracle Linux 9 ARM64, non-root SSH key-only login (`PasswordAuthentication no`, `PermitRootLogin no`), OCI Security List + `ufw` (`80`, `443`, IP-restricted `22`), `fail2ban`, `unattended-upgrades`, NTP clock sync, secrets stored in root-owned `chmod 600 /etc/streetlens/backend.env` (never in Git/Docker image).

## 3. Backups, Migrations & Legal Release Gate
- Flyway migrations (`V1`..`V6`) are the single source of truth; `spring.jpa.hibernate.ddl-auto=validate`.
- Supplement Neon Free's 6-hour restore window with scheduled encrypted `pg_dump` backups; quarterly restoration test.
- **Legal Release Gate (`NEEDS QUALIFIED LEGAL REVIEW`):** Review DPDP Act 2023 & DPDP Rules 2025 (`G.S.R. 846(E)`, core Rules 6/7/8 effective `13 May 2027`), CERT-In `20(3)/2022` (180-day ICT logs in Indian jurisdiction — note **an `ap-hyderabad-1` VM alone does not make Neon SG, Brevo EU, or Firebase global compliant**), Brevo EU data-processing/retention config (**default is indefinite**; configurable `1–24 months` — note **setting a retention period does not by itself establish GDPR or DPDP compliance**; counsel must confirm the lawful period and cross-border disclosures), and privacy notices before production launch.

## 4. Official Provider & Regulatory Source References (Checked `2027-01-02`)
| Area | Topic | Official Source URL | Status / Note |
|---|---|---|---|
| **Oracle OCI** | Always Free A1 allowances (`1,500` OCPU-hr, `9,000` GB-hr, idle reclamation) | https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm | Verified `2027-01-02` |
| **Oracle OCI** | Billing, budgets, signup/PAYG verification holds | https://docs.oracle.com/en-us/iaas/Content/Billing/Concepts/billingoverview.htm | `$1` signup / `$100` PAYG hold amounts also `UNVERIFIED` on live checkout until signup |
| **Oracle OCI** | Home-region lock & A1 host capacity | https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm | Actual Chennai RTT `UNVERIFIED` until provisioned |
| **Brevo** | `POST /v3/smtp/email` send endpoint | https://developers.brevo.com/reference/send-transac-email | Verified `2027-01-02` |
| **Brevo** | API rate limits (`1,000 RPS / 3.6M RPH`, `429`) | https://developers.brevo.com/docs/api-limits | Verified `2027-01-02` (distinct from daily plan quota) |
| **Brevo** | API concepts & `api-key` authentication | https://developers.brevo.com/docs/how-it-works | Verified `2027-01-02` |
| **Brevo** | Idempotency (`headers.idempotencyKey`, UUID v4, 30-min TTL, `duplicate_parameter`) | https://developers.brevo.com/docs/heterogenous-versions-batch-emails | Verified `2027-01-02` |
| **Brevo** | Free-plan daily email quota (`300/day`, overflow queue) | https://help.brevo.com/hc/en-us/articles/8292912279954-Add-or-remove-emails-from-your-plan | Verified `2027-01-02`; reset timezone configured per account in `Settings > General` |
| **Brevo** | Domain authentication (Brevo code TXT, DKIM, DMARC) | https://help.brevo.com/hc/en-us/articles/12163873383186-Authenticate-your-domain-with-Brevo-Brevo-code-DKIM-DMARC | Verified `2027-01-02` |
| **Brevo** | Transactional log retention (`1–24 months`, default indefinite) | https://help.brevo.com/hc/en-us/articles/4415743225746-Configure-a-custom-retention-period-for-your-transactional-logs-and-email-previews | Verified `2027-01-02`; configure explicitly before launch |
| **Brevo** | API key management | https://help.brevo.com/hc/en-us/articles/209467485-Create-and-manage-your-API-keys | Verified `2027-01-02` |
| **Firebase FCM** | HTTP v1 message concepts & options | https://firebase.google.com/docs/cloud-messaging/concept-options | Verified `2027-01-02` |
| **Firebase FCM** | Sending via Admin SDK / HTTP v1 & error codes (`UNREGISTERED`, `INVALID_ARGUMENT`) | https://firebase.google.com/docs/cloud-messaging/send-message | Verified `2027-01-02` |
| **Firebase FCM** | REST v1 `projects.messages.send` reference | https://firebase.google.com/docs/reference/fcm/rest/v1/projects.messages/send | Verified `2027-01-02` |
| **Firebase FCM** | Flutter foreground/background/terminated handling, Android 13+ & iOS APNs | https://firebase.google.com/docs/cloud-messaging/flutter/receive | Verified `2027-01-02` |
| **Legal (India)** | DPDP Rules 2025 (`G.S.R. 846(E)`) & commencement schedule | https://www.meity.gov.in/data-protection/dpdp-rules-2025 | `NEEDS QUALIFIED LEGAL REVIEW` |
| **Legal (India)** | MeitY Acts & Policies / DPDP Act 2023 | https://www.meity.gov.in/content/acts-and-policies | `NEEDS QUALIFIED LEGAL REVIEW` |
| **Legal (India)** | Gazette of India (e-Gazette) notifications | https://egazette.gov.in/ | `NEEDS QUALIFIED LEGAL REVIEW` |
| **Legal (India)** | CERT-In Directions `20(3)/2022` (`28 Apr 2022`) | https://www.cert-in.org.in/PDF/CERT-In_Directions_70B_28.04.2022.pdf | `NEEDS QUALIFIED LEGAL REVIEW` |
