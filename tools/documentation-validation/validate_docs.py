import pathlib
import sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]

REQUIRED_SKILLS = [
    "streetlens-core", "streetlens-springboot-backend", "streetlens-flutter-mobile",
    "streetlens-firebase-auth", "streetlens-jwt-security", "streetlens-neon-postgres",
    "streetlens-cloudinary", "streetlens-api-contract", "streetlens-geospatial-data",
    "streetlens-security-privacy", "streetlens-testing", "streetlens-admin-web",
    "streetlens-documentation-orchestrator",
]

REQUIRED_TABLES = [
    "user_profiles", "roles", "user_roles", "refresh_tokens", "email_otp_challenges",
    "pilot_areas", "roads", "road_segments", "pedestrian_segments", "crossings",
    "infrastructure_observations", "user_reports", "report_media", "report_status_history",
    "moderation_actions", "data_sources", "collection_runs", "data_quality_metrics", "audit_logs",
]

TYPED_PAGINATION = [
    "PaginatedStreetsResponse", "PaginatedReportsResponse",
    "PaginatedModerationReportsResponse", "PaginatedCollectionRunsResponse",
    "PaginatedAuditLogsResponse",
]

def run_validation(root: pathlib.Path = ROOT) -> tuple[int, list[str]]:
    failures = []
    checks = 0

    def check(name: str, cond: bool, detail: str = ""):
        nonlocal checks
        checks += 1
        if cond:
            print(f"[PASS] {name}")
        else:
            print(f"[FAIL] {name}: {detail}")
            failures.append(f"{name}: {detail}")

    openapi_file = root / "docs" / "api" / "openapi.yaml"
    data = yaml.safe_load(openapi_file.read_text(encoding="utf-8"))
    check("OpenAPI 3.0.3 version", data.get("openapi") == "3.0.3", str(data.get("openapi")))

    paths = data.get("paths", {})
    schemas = data.get("components", {}).get("schemas", {})
    op_ids, dup_ops, missing_meta, missing_sec, missing_401_403 = [], [], [], [], []

    for path, methods in paths.items():
        for method, op in methods.items():
            op_id = op.get("operationId")
            if not op_id or op_id in op_ids:
                dup_ops.append(f"{method} {path}")
            else:
                op_ids.append(op_id)
            if not op.get("summary") or not op.get("description") or not op.get("tags"):
                missing_meta.append(f"{method} {path}")
            if op.get("security"):
                if not op.get("x-required-roles"):
                    missing_sec.append(f"{method} {path}")
                resps = op.get("responses", {})
                if "401" not in resps or "403" not in resps:
                    missing_401_403.append(f"{method} {path}")

    check("All 39+ operations have unique operationId", len(dup_ops) == 0 and len(op_ids) >= 39, f"count={len(op_ids)}")
    check("All operations have summary, description, tags", len(missing_meta) == 0, str(missing_meta))
    check("Protected operations declare x-required-roles", len(missing_sec) == 0, str(missing_sec))
    check("Protected operations declare 401 and 403", len(missing_401_403) == 0, str(missing_401_403))
    check("Typed pagination schemas present", all(s in schemas for s in TYPED_PAGINATION))
    check("Typed GeoJSON schemas present", all(s in schemas for s in ["GeoJsonPosition", "GeoJsonPoint", "GeoJsonLineString", "GeoJsonPolygon", "GeoJsonFeature", "GeoJsonFeatureCollection"]))
    check("StreetDetailResponse schema present", "StreetDetailResponse" in schemas)
    sd_props = schemas.get("StreetDetailResponse", {}).get("properties", {})
    check("StreetDetailResponse has S-07 fields", all(f in sd_props for f in ["pilotAreaName", "footpathStatus", "accessibilityStatus", "tactilePaving", "freshnessState"]))
    check("UserRolesResponse schema present", "UserRolesResponse" in schemas)
    check("RejectReportRequest requires reason", "reason" in schemas.get("RejectReportRequest", {}).get("required", []))
    rmc_props = schemas.get("ReportMediaConfirmRequest", {}).get("properties", {})
    check("ReportMediaConfirmRequest does not trust client secureUrl/sizeBytes", "cloudinaryPublicId" in rmc_props and "secureUrl" not in rmc_props and "sizeBytes" not in rmc_props)
    check("ModerationReportResponse has mediaUrls", "mediaUrls" in str(schemas.get("ModerationReportResponse", {})))
    cld_txt = (root / ".agent" / "skills" / "streetlens-cloudinary" / "SKILL.md").read_text(encoding="utf-8")
    check("Cloudinary skill requires independent verification", "independently verifies" in cld_txt)

    geo08 = paths.get("/areas/{slug}/streets", {}).get("get", {})
    geo08_params = [p.get("name") for p in geo08.get("parameters", [])]
    check("GEO-08 /areas/{slug}/streets has sort parameter", "sort" in geo08_params, str(geo08_params))
    check("Report draft-to-pending /reports/{id}/submit present", "/reports/{id}/submit" in paths)
    check("Report explicit withdrawal /reports/{id}/withdraw present", "/reports/{id}/withdraw" in paths)

    db_txt = (root / "docs" / "architecture" / "DATABASE_DESIGN.md").read_text(encoding="utf-8")
    check("DATABASE_DESIGN includes draft and withdrawn report statuses", "'draft'" in db_txt and "'withdrawn'" in db_txt)

    dq_txt = (root / "docs" / "data" / "DATA_QUALITY_RULES.md").read_text(encoding="utf-8")
    check("DATA_QUALITY_RULES separates evidence and freshness", "Freshness State" in dq_txt and "outdated" not in dq_txt.lower())

    admin_api_txt = (root / "docs" / "api" / "ADMIN_API_SPECIFICATION.md").read_text(encoding="utf-8")
    check("ADMIN_API_SPECIFICATION uses typed pagination", "PaginatedModerationReportsResponse" in admin_api_txt and "PaginatedAuditLogsResponse" in admin_api_txt)

    db_ref = yaml.safe_load((root / "docs" / "architecture" / "database-schema-reference.yaml").read_text(encoding="utf-8"))
    db_tables = db_ref.get("tables", {})
    check("All 19 required tables in database-schema-reference.yaml", all(t in db_tables for t in REQUIRED_TABLES))

    auth_txt = (root / "docs" / "architecture" / "AUTHENTICATION_AND_AUTHORIZATION.md").read_text(encoding="utf-8")
    sec_txt = (root / "docs" / "architecture" / "SECURITY_ARCHITECTURE.md").read_text(encoding="utf-8")
    check("Auth & Security use RS256 without ES256", "RS256" in auth_txt and "ES256" not in auth_txt and "ES256" not in sec_txt)
    check("Auth uses HMAC-SHA-256 without BCrypt", "HMAC-SHA-256" in auth_txt and "BCrypt" not in auth_txt)
    check("Auth & Security use shared streetlens-api audience", "aud=streetlens-api" in auth_txt and "aud=streetlens-api" in sec_txt)

    trace_txt = (root / "docs" / "product" / "REQUIREMENT_TRACEABILITY_MATRIX.md").read_text(encoding="utf-8")
    check("Traceability includes GEO-08", "GEO-08" in trace_txt)

    ux_txt = (root / "docs" / "ux" / "MOBILE_SCREEN_SPECIFICATIONS.md").read_text(encoding="utf-8")
    check("Mobile UX integrates GEO-08", "GEO-08" in ux_txt)
    check("Mobile S-07 uses approvedReports[]", "approvedReports[]" in ux_txt)
    check("Mobile S-08 calls /reports/:id/submit", "/reports/:id/submit" in ux_txt)
    check("WEB_ADMIN_SCREEN_SPECIFICATIONS.md exists", (root / "docs" / "ux" / "WEB_ADMIN_SCREEN_SPECIFICATIONS.md").exists())

    skills = [p.parent.name for p in (root / ".agent" / "skills").glob("*/SKILL.md")]
    check("All 13 required authoritative skills present", all(s in skills for s in REQUIRED_SKILLS))
    check("No legacy duplicate skills in docs/agent-skills", len(list((root / "docs" / "agent-skills").glob("*/SKILL.md"))) == 0)

    agents_txt = (root / "AGENTS.md").read_text(encoding="utf-8")
    check("AGENTS.md Phase 2.3 status", "Phase 2.3 complete — awaiting product-owner approval." in agents_txt)

    cmd_txt = (root / "docs" / "implementation" / "COMMAND_REFERENCE.md").read_text(encoding="utf-8")
    check("COMMAND_REFERENCE uses Maven for backend", "mvnw.cmd" in cmd_txt)

    env_txt = (root / "docs" / "implementation" / "ENVIRONMENT_SETUP.md").read_text(encoding="utf-8")
    env_ex = (root / ".env.example").read_text(encoding="utf-8") if (root / ".env.example").exists() else ""
    if env_ex:
        check(".env.example uses streetlens-api audience and OTP_HMAC_SECRET", "JWT_AUDIENCE=streetlens-api" in env_ex and "OTP_HMAC_SECRET=" in env_ex)
    uj_txt = (root / "docs" / "product" / "USER_JOURNEYS.md").read_text(encoding="utf-8")
    check("USER_JOURNEYS does not use Supabase", "Supabase" not in uj_txt)
    dep_txt = (root / "docs" / "architecture" / "DEPLOYMENT_AND_OPERATIONS.md").read_text(encoding="utf-8")
    check("DEPLOYMENT_AND_OPERATIONS does not use Supabase or Fastify", "Supabase" not in dep_txt and "Fastify" not in dep_txt)
    flag_ref = paths.get("/moderation/reports/{id}/flag", {}).get("post", {}).get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {}).get("$ref", "")
    check("Flag endpoint uses FlagReportRequest", "FlagReportRequest" in flag_ref, flag_ref)
    check("Traceability includes RPT-08", "RPT-08" in trace_txt)

    print(f"\nTotal checks: {checks} | Failures: {len(failures)}")
    return checks, failures

if __name__ == "__main__":
    _, failures = run_validation()
    if failures:
        sys.exit(1)
