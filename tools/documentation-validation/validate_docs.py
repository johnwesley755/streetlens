import pathlib
import re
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

REQUIRED_SKILL_SECTIONS = [
    "## Activation Conditions",
    "## Purpose & Scope",
    "## Responsibilities",
    "## Required Files to Read",
    "## Technology & Architecture Rules",
    "## Workflow",
    "## Security & Privacy Constraints",
    "## Failure & Edge Cases",
    "## Testing & Validation Requirements",
    "## Completion Checklist",
    "## Related Skills",
    "## Prohibited Actions",
]

REQUIRED_TABLES = [
    "user_profiles", "roles", "user_roles", "refresh_tokens", "email_otp_challenges",
    "pilot_areas", "roads", "road_segments", "pedestrian_segments", "crossings",
    "infrastructure_observations", "user_reports", "report_media", "report_status_history",
    "moderation_actions", "data_sources", "collection_runs", "data_quality_metrics", "audit_logs",
    "device_registrations", "notification_preferences", "notifications",
    "notification_outbox", "notification_deliveries", "email_outbox", "email_daily_usage",
]

REPORT_STATES = ["draft", "pending", "approved", "rejected", "flagged", "resolved", "expired", "withdrawn"]
NON_DRAFT_REPORT_STATES = [s for s in REPORT_STATES if s != "draft"]

TYPED_PAGINATION = [
    "PaginatedStreetsResponse", "PaginatedReportsResponse",
    "PaginatedModerationReportsResponse", "PaginatedCollectionRunsResponse",
    "PaginatedAuditLogsResponse",
]

def _collect_refs(obj, found=None):
    if found is None:
        found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "$ref" and isinstance(v, str):
                found.append(v)
            else:
                _collect_refs(v, found)
    elif isinstance(obj, list):
        for item in obj:
            _collect_refs(item, found)
    return found

def _resolve_ref(doc, ref: str) -> bool:
    if not ref.startswith("#/"):
        return False
    cur = doc
    for part in ref[2:].split("/"):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return False
    return True

def _strip_superseded_section(md_text: str) -> str:
    # Exclude explicitly labeled superseded/rejected historical section at bottom of TECH_STACK_AND_AUTH_DECISIONS.md
    return re.split(r"^##\s+\d*\.*\s*Superseded Decisions Note", md_text, flags=re.MULTILINE)[0]

def run_validation(root: pathlib.Path = ROOT, verbose: bool = True) -> tuple[int, list[str]]:
    failures = []
    checks = 0

    def check(name: str, cond: bool, detail: str = ""):
        nonlocal checks
        checks += 1
        if cond:
            if verbose:
                print(f"[PASS] {name}")
        else:
            msg = f"{name}: {detail}" if detail else name
            if verbose:
                print(f"[FAIL] {msg}")
            failures.append(msg)

    # --- OpenAPI YAML & Structural Checks ---
    openapi_file = root / "docs" / "api" / "openapi.yaml"
    data = yaml.safe_load(openapi_file.read_text(encoding="utf-8"))
    check("OpenAPI 3.0.3 version", data.get("openapi") == "3.0.3", str(data.get("openapi")))

    paths = data.get("paths", {})
    schemas = data.get("components", {}).get("schemas", {})

    broken_refs = [r for r in _collect_refs(data) if not _resolve_ref(data, r)]
    check("All OpenAPI $ref references resolve", len(broken_refs) == 0, str(broken_refs))

    op_ids, dup_ops, missing_meta, missing_sec, missing_401_403, body_on_204 = [], [], [], [], [], []
    for path, methods in paths.items():
        for method, op in methods.items():
            op_id = op.get("operationId")
            if not op_id or op_id in op_ids:
                dup_ops.append(f"{method} {path}")
            else:
                op_ids.append(op_id)
            if not op.get("summary") or not op.get("description") or not op.get("tags"):
                missing_meta.append(f"{method} {path}")
            resps = op.get("responses", {})
            if "204" in resps and "content" in resps["204"]:
                body_on_204.append(f"{method} {path}")
            if op.get("security"):
                if not op.get("x-required-roles"):
                    missing_sec.append(f"{method} {path}")
                if "401" not in resps or "403" not in resps:
                    missing_401_403.append(f"{method} {path}")

    check("All 40+ operations have unique operationId", len(dup_ops) == 0 and len(op_ids) >= 40, f"count={len(op_ids)}, dups={dup_ops}")
    check("All operations have summary, description, tags", len(missing_meta) == 0, str(missing_meta))
    check("Protected operations declare x-required-roles", len(missing_sec) == 0, str(missing_sec))
    check("Protected operations declare 401 and 403", len(missing_401_403) == 0, str(missing_401_403))
    check("No 204 responses declare a body", len(body_on_204) == 0, str(body_on_204))

    check("Typed pagination schemas present", all(s in schemas for s in TYPED_PAGINATION))
    check("Typed GeoJSON schemas present", all(s in schemas for s in ["GeoJsonPosition", "GeoJsonPoint", "GeoJsonLineString", "GeoJsonPolygon", "GeoJsonFeature", "GeoJsonFeatureCollection"]))
    # Owner-facing ReportDetailResponse vs ModerationReportResponse
    rpt_get_op = paths.get("/reports/{id}", {}).get("get", {})
    rpt_get_ref = rpt_get_op.get("responses", {}).get("200", {}).get("content", {}).get("application/json", {}).get("schema", {}).get("$ref", "")
    check("GET /reports/{id} returns ReportDetailResponse", rpt_get_ref.endswith("/ReportDetailResponse"), rpt_get_ref)
    check("GET /reports/{id} is strictly owner-only (x-owner-only: true)", rpt_get_op.get("x-owner-only") is True)
    mod_get_roles = paths.get("/moderation/reports/{id}", {}).get("get", {}).get("x-required-roles", [])
    check("GET /moderation/reports/{id} restricted to moderator/admin", mod_get_roles == ["moderator", "admin"], str(mod_get_roles))
    rd_allof = schemas.get("ReportDetailResponse", {}).get("allOf", [{}, {}])
    rd_obj = rd_allof[1] if len(rd_allof) > 1 else {}
    rd_props = rd_obj.get("properties", {})
    check("ReportDetailResponse includes media, statusHistory, updatedAt without moderator-only fields",
          all(k in rd_props for k in ["media", "statusHistory", "updatedAt"]) and "moderationActions" not in rd_props and "reporterDisplayName" not in rd_props)
    check("ReportMediaItem schema present", all(k in schemas.get("ReportMediaItem", {}).get("properties", {}) for k in ["id", "secureUrl", "mimeType", "sizeBytes"]))

    # Nullable observedAt, sourceModifiedAt, retrievedAt, wheelchairAccess
    sd_props = schemas.get("StreetDetailResponse", {}).get("properties", {})
    check("StreetDetailResponse has S-07 fields", all(f in sd_props for f in ["pilotAreaName", "footpathStatus", "accessibilityStatus", "wheelchairAccess", "tactilePaving", "freshnessState", "approvedReports", "sourceModifiedAt", "retrievedAt", "observedAt"]))
    check("StreetDetailResponse.observedAt is nullable", sd_props.get("observedAt", {}).get("nullable") is True and "observedAt" not in schemas.get("StreetDetailResponse", {}).get("required", []))
    wa_enum = sd_props.get("wheelchairAccess", {}).get("enum", [])
    check("StreetDetailResponse.wheelchairAccess preserves limited without conflicting", "limited" in wa_enum and "conflicting" not in wa_enum, str(wa_enum))

    # Auth email collision 409
    fb_409 = paths.get("/auth/firebase-exchange", {}).get("post", {}).get("responses", {}).get("409", {})
    check("POST /auth/firebase-exchange declares 409 ACCOUNT_EMAIL_CONFLICT", "ACCOUNT_EMAIL_CONFLICT" in fb_409.get("description", ""), str(fb_409))
    check("UserRolesResponse schema present", "UserRolesResponse" in schemas)
    check("RejectReportRequest and FlagReportRequest require reason", "reason" in schemas.get("RejectReportRequest", {}).get("required", []) and "reason" in schemas.get("FlagReportRequest", {}).get("required", []))
    flag_ref = paths.get("/moderation/reports/{id}/flag", {}).get("post", {}).get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {}).get("$ref", "")
    check("Flag endpoint uses FlagReportRequest", flag_ref.endswith("/FlagReportRequest"), flag_ref)
    rmc_props = schemas.get("ReportMediaConfirmRequest", {}).get("properties", {})
    check("ReportMediaConfirmRequest does not trust client secureUrl/sizeBytes/mimeType", "cloudinaryPublicId" in rmc_props and not any(k in rmc_props for k in ["secureUrl", "sizeBytes", "mimeType"]))
    mod_props = str(schemas.get("ModerationReportResponse", {}))
    check("ModerationReportResponse has mediaUrls, statusHistory, moderationActions", all(k in mod_props for k in ["mediaUrls", "statusHistory", "moderationActions", "reporterDisplayName"]))

    # --- Report Lifecycle & State Machine ---
    report_status_enum = schemas.get("ReportResponse", {}).get("properties", {}).get("status", {}).get("enum", [])
    check("OpenAPI ReportResponse includes all 8 report states", set(REPORT_STATES) == set(report_status_enum), str(report_status_enum))
    draft_del_desc = paths.get("/reports/{id}", {}).get("delete", {}).get("responses", {}).get("204", {}).get("description", "")
    check("OpenAPI draft DELETE 204 is not described as Withdrawn", "withdrawn" not in draft_del_desc.lower() and "draft" in draft_del_desc.lower(), draft_del_desc)
    check("OpenAPI draft PATCH/DELETE return 409 on non-draft", "409" in paths.get("/reports/{id}", {}).get("patch", {}).get("responses", {}) and "409" in paths.get("/reports/{id}", {}).get("delete", {}).get("responses", {}))
    check("OpenAPI includes /reports/{id}/submit (RPT-08) and /reports/{id}/withdraw (RPT-09)", "/reports/{id}/submit" in paths and "/reports/{id}/withdraw" in paths)
    geo08_params = [p.get("name") for p in paths.get("/areas/{slug}/streets", {}).get("get", {}).get("parameters", [])]
    check("GEO-08 /areas/{slug}/streets has sort parameter", "sort" in geo08_params, str(geo08_params))
    pa_schema = schemas.get("PilotAreaResponse", {})
    pa_mfp = pa_schema.get("properties", {}).get("mappedFootpathPercentage", {})
    pa_mfp_desc = str(pa_mfp.get("description", ""))
    check("PilotAreaResponse requires numeric mappedFootpathPercentage (0..100) over active segments",
          "mappedFootpathPercentage" in pa_schema.get("required", [])
          and pa_mfp.get("type") == "number"
          and pa_mfp.get("minimum") == 0
          and pa_mfp.get("maximum") == 100
          and "road_segments.is_active = true" in pa_mfp_desc
          and "roads.is_active = true" in pa_mfp_desc
          and "0.00" in pa_mfp_desc
          and "Data pending" in pa_mfp_desc,
          str(pa_mfp))
    dqm_schema = schemas.get("DataQualityMetricsResponse", {}).get("properties", {})
    check("DataQualityMetricsResponse constrains totalSegments >= 0 and active mappedFootpathPercentage 0..100",
          dqm_schema.get("totalSegments", {}).get("minimum") == 0
          and "is_active = true" in str(dqm_schema.get("totalSegments", {}).get("description", ""))
          and dqm_schema.get("mappedFootpathPercentage", {}).get("minimum") == 0
          and dqm_schema.get("mappedFootpathPercentage", {}).get("maximum") == 100
          and "NULLIF(total_active_segments, 0)" in str(dqm_schema.get("mappedFootpathPercentage", {}).get("description", "")),
          str(dqm_schema))
    expected_query_specs = {
        "/moderation/reports": {
            "status": {"default": "pending", "enum": NON_DRAFT_REPORT_STATES},
            "page": {"type": "integer", "default": 0, "minimum": 0},
            "size": {"type": "integer", "default": 20, "minimum": 1, "maximum": 50},
        },
        "/reports/mine": {
            "page": {"type": "integer", "default": 0, "minimum": 0},
            "size": {"type": "integer", "default": 20, "minimum": 1, "maximum": 50},
        },
        "/streets/search": {
            "q": {"required": True, "type": "string", "minLength": 2},
            "areaSlug": {"type": "string"},
            "page": {"type": "integer", "default": 0, "minimum": 0},
            "size": {"type": "integer", "default": 20, "minimum": 1, "maximum": 50},
            "sort": {"type": "string", "default": "name,asc", "enum": ["name,asc", "name,desc"]},
        },
        "/admin/collection-runs": {
            "page": {"type": "integer", "default": 0, "minimum": 0},
            "size": {"type": "integer", "default": 20, "minimum": 1, "maximum": 50},
        },
        "/admin/data-quality": {
            "areaSlug": {"type": "string"},
        },
        "/admin/audit-logs": {
            "page": {"type": "integer", "default": 0, "minimum": 0},
            "size": {"type": "integer", "default": 50, "minimum": 1, "maximum": 50},
        },
    }
    qp_issues = []
    for qpath, param_specs in expected_query_specs.items():
        actual_params = {p.get("name"): p for p in paths.get(qpath, {}).get("get", {}).get("parameters", []) if p.get("in") == "query"}
        extra = sorted(set(actual_params.keys()) - set(param_specs.keys()))
        if extra:
            qp_issues.append(f"{qpath}: undocumented extra params {extra}")
        for pname, expected in param_specs.items():
            if pname not in actual_params:
                qp_issues.append(f"{qpath}: missing {pname}")
                continue
            pobj = actual_params[pname]
            pschema = pobj.get("schema", {})
            if expected.get("required") and pobj.get("required") is not True:
                qp_issues.append(f"{qpath}.{pname}: must be required")
            for k in ("type", "default", "minimum", "maximum", "minLength", "enum"):
                if k in expected and pschema.get(k) != expected[k]:
                    qp_issues.append(f"{qpath}.{pname}.{k}: expected {expected[k]!r}, got {pschema.get(k)!r}")
    check("Paginated/filtered OpenAPI operations declare required query parameters", len(qp_issues) == 0, str(qp_issues))
    mod_status_enum = set()
    for p in paths.get("/moderation/reports", {}).get("get", {}).get("parameters", []):
        if p.get("name") == "status":
            mod_status_enum = set(p.get("schema", {}).get("enum", []))
    check("GET /moderation/reports excludes draft from status filter while preserving lifecycle",
          "draft" not in mod_status_enum
          and mod_status_enum == set(NON_DRAFT_REPORT_STATES)
          and "draft" in set(report_status_enum)
          and "draft" in paths.get("/moderation/reports", {}).get("get", {}).get("description", "").lower(),
          str(sorted(mod_status_enum)))

    # --- Notifications, Devices & Preferences OpenAPI Checks (NTF-01..NTF-08) ---
    ntf_endpoints = [
        ("post", "/notifications/devices"),
        ("delete", "/notifications/devices/{id}"),
        ("get", "/notifications"),
        ("get", "/notifications/unread-count"),
        ("patch", "/notifications/{id}/read"),
        ("post", "/notifications/read-all"),
        ("get", "/users/me/notification-preferences"),
        ("patch", "/users/me/notification-preferences"),
    ]
    ntf_issues = []
    for method, npath in ntf_endpoints:
        op = paths.get(npath, {}).get(method)
        if not op:
            ntf_issues.append(f"missing {method.upper()} {npath}")
            continue
        if op.get("x-owner-only") is not True:
            ntf_issues.append(f"{method.upper()} {npath} missing x-owner-only: true")
        if op.get("x-required-roles") != ["user", "moderator", "admin"]:
            ntf_issues.append(f"{method.upper()} {npath} unexpected roles {op.get('x-required-roles')}")
    check("OpenAPI NTF-01..NTF-08 endpoints present, owner-only, and role-scoped", len(ntf_issues) == 0, str(ntf_issues))
    dev_post_409 = paths.get("/notifications/devices", {}).get("post", {}).get("responses", {}).get("409", {})
    check("POST /notifications/devices declares 409 DEVICE_TOKEN_CONFLICT", "DEVICE_TOKEN_CONFLICT" in dev_post_409.get("description", ""), str(dev_post_409))
    dev_resp_props = schemas.get("DeviceRegistrationResponse", {}).get("properties", {})
    check("DeviceRegistrationResponse does not expose raw fcmToken", bool(dev_resp_props) and "fcmToken" not in dev_resp_props and "fcm_token" not in dev_resp_props, str(list(dev_resp_props.keys())))
    notif_get_params = {p.get("name"): p.get("schema", {}) for p in paths.get("/notifications", {}).get("get", {}).get("parameters", []) if p.get("in") == "query"}
    check("GET /notifications declares page, size (1..50), and unreadOnly query params",
          notif_get_params.get("page", {}).get("default") == 0
          and notif_get_params.get("size", {}).get("default") == 20
          and notif_get_params.get("size", {}).get("maximum") == 50
          and notif_get_params.get("unreadOnly", {}).get("type") == "boolean"
          and notif_get_params.get("unreadOnly", {}).get("default") is False,
          str(notif_get_params))

    # --- Database YAML & Markdown Checks ---
    db_ref = yaml.safe_load((root / "docs" / "architecture" / "database-schema-reference.yaml").read_text(encoding="utf-8"))
    db_tables = db_ref.get("tables", {})
    check("All 26 required tables in database-schema-reference.yaml", all(t in db_tables for t in REQUIRED_TABLES), f"missing={[t for t in REQUIRED_TABLES if t not in db_tables]}")
    np_cols = db_tables.get("notification_preferences", {}).get("columns", {})
    check("notification_preferences defaults push_enabled and email_reports_enabled to false",
          np_cols.get("push_enabled", {}).get("default") is False and np_cols.get("email_reports_enabled", {}).get("default") is False,
          str(np_cols))
    dr_table = db_tables.get("device_registrations", {})
    dr_cols = dr_table.get("columns", {})
    dr_puis = dr_table.get("partial_unique_indexes", [])
    check("device_registrations has nullable fcm_token_hash with active-only partial unique index and nullable fcm_token_encrypted",
          dr_cols.get("fcm_token_hash", {}).get("nullable") is True
          and dr_cols.get("fcm_token_hash", {}).get("unique") is not True
          and any("is_active = true AND fcm_token_hash IS NOT NULL" in str(idx.get("where", "")) and "fcm_token_hash" in idx.get("columns", []) for idx in dr_puis)
          and dr_cols.get("fcm_token_encrypted", {}).get("nullable") is True,
          f"hash={dr_cols.get('fcm_token_hash')} puis={dr_puis}")
    check("device_registrations defines independent hmac_key_version and encryption_key_version",
          "hmac_key_version" in dr_cols and "encryption_key_version" in dr_cols
          and dr_cols.get("hmac_key_version", {}).get("nullable") is False
          and dr_cols.get("encryption_key_version", {}).get("nullable") is False)
    nd_cols = db_tables.get("notification_deliveries", {}).get("columns", {})
    check("notification_deliveries has claim_token, lease_expires_at, and unique dedup_key",
          "claim_token" in nd_cols and "lease_expires_at" in nd_cols and nd_cols.get("dedup_key", {}).get("unique") is True)
    no_cols = db_tables.get("notification_outbox", {}).get("columns", {})
    check("notification_outbox pure-DB expansion omits unnecessary lease columns",
          "claim_token" not in no_cols and "lease_expires_at" not in no_cols)
    eo_cols = db_tables.get("email_outbox", {}).get("columns", {})
    check("email_outbox has unique idempotency_key, quota_reserved_date, and nullable payload_json",
          eo_cols.get("idempotency_key", {}).get("unique") is True
          and "quota_reserved_date" in eo_cols
          and eo_cols.get("payload_json", {}).get("nullable") is True)
    edu_table = db_tables.get("email_daily_usage", {})
    edu_cols = edu_table.get("columns", {})
    check("email_daily_usage tracks otp_count and lifecycle_count using BREVO_QUOTA_TIMEZONE pessimistic reservations",
          "otp_count" in edu_cols and "lifecycle_count" in edu_cols
          and "BREVO_QUOTA_TIMEZONE" in str(edu_table.get("purpose", ""))
          and "pessimistic" in str(edu_table.get("purpose", "")).lower())

    malformed_cols = []
    bad_pks = []
    broken_fks = []
    missing_on_delete = []
    bad_idx_cols = []
    missing_gist = []
    bad_srid = []
    for tname, tdef in db_tables.items():
        cols = tdef.get("columns")
        if not isinstance(cols, dict) or len(cols) == 0:
            malformed_cols.append(f"{tname} (columns not structured dict)")
            continue
        pks = tdef.get("primary_key", [])
        if not pks or any(pk not in cols for pk in pks):
            bad_pks.append(f"{tname}: {pks}")
        for cname, cdef in cols.items():
            if not isinstance(cdef, dict) or "type" not in cdef or "nullable" not in cdef:
                malformed_cols.append(f"{tname}.{cname}")
                continue
            fk = cdef.get("fk")
            if fk:
                if "." not in fk:
                    broken_fks.append(f"{tname}.{cname} -> {fk}")
                else:
                    ref_t, ref_c = fk.split(".", 1)
                    if ref_t not in db_tables or ref_c not in db_tables[ref_t].get("columns", {}):
                        broken_fks.append(f"{tname}.{cname} -> {fk}")
                if not cdef.get("on_delete"):
                    missing_on_delete.append(f"{tname}.{cname}")
            ctype = str(cdef.get("type", ""))
            if ctype.startswith("geometry("):
                if cdef.get("srid") != 4326 or "4326" not in ctype:
                    bad_srid.append(f"{tname}.{cname}")
                idxs = tdef.get("indexes", [])
                has_gist = any(idx.get("type") == "gist" and cname in idx.get("columns", []) for idx in idxs)
                if not has_gist:
                    missing_gist.append(f"{tname}.{cname}")
        for idx in tdef.get("indexes", []):
            for ic in idx.get("columns", []):
                if ic not in cols:
                    bad_idx_cols.append(f"{tname}.{idx.get('name')}.{ic}")

    check("All DB columns have structured type and nullable definitions", len(malformed_cols) == 0, str(malformed_cols))
    check("All DB primary keys reference valid columns", len(bad_pks) == 0, str(bad_pks))
    check("All DB foreign-key targets resolve", len(broken_fks) == 0, str(broken_fks))
    check("All DB foreign keys declare on_delete behaviour", len(missing_on_delete) == 0, str(missing_on_delete))
    check("All DB index definitions reference existing columns", len(bad_idx_cols) == 0, str(bad_idx_cols))
    check("All PostGIS geometry columns use SRID 4326", len(bad_srid) == 0 and db_ref.get("srid") == 4326, str(bad_srid))
    check("All PostGIS geometry columns have GiST indexes", len(missing_gist) == 0, str(missing_gist))

    # Report category enum parity between OpenAPI and DB
    api_cats = set(schemas.get("ReportCategory", {}).get("enum", []))
    db_cat_check = db_tables.get("user_reports", {}).get("columns", {}).get("category", {}).get("check", "")
    check("ReportCategory enum matches DB user_reports.category CHECK", len(api_cats) == 7 and all(f"'{c}'" in db_cat_check for c in api_cats), str(api_cats))

    # Idempotency keys, is_active across all 4 OSM tables, unique OSM IDs & timestamp separation
    check("All 4 OSM tables (roads, road_segments, pedestrian_segments, crossings) have is_active",
          all("is_active" in db_tables.get(t, {}).get("columns", {}) for t in ["roads", "road_segments", "pedestrian_segments", "crossings"]))
    roads_uqs = [uc.get("columns", []) for uc in db_tables.get("roads", {}).get("unique_constraints", [])]
    cross_uqs = [uc.get("columns", []) for uc in db_tables.get("crossings", {}).get("unique_constraints", [])]
    check("roads.geometry is MultiLineString SRID 4326 and road_segments.geometry is LineString SRID 4326",
          db_tables.get("roads", {}).get("columns", {}).get("geometry", {}).get("type") == "geometry(MultiLineString, 4326)" and
          db_tables.get("road_segments", {}).get("columns", {}).get("geometry", {}).get("type") == "geometry(LineString, 4326)")
    check("roads.osm_way_id is NOT NULL",
          db_tables.get("roads", {}).get("columns", {}).get("osm_way_id", {}).get("nullable") is False)
    check("crossings.osm_node_id is NOT NULL",
          db_tables.get("crossings", {}).get("columns", {}).get("osm_node_id", {}).get("nullable") is False)
    check("roads uses composite UNIQUE (pilot_area_id, osm_way_id) without global unique",
          ["pilot_area_id", "osm_way_id"] in roads_uqs and db_tables.get("roads", {}).get("columns", {}).get("osm_way_id", {}).get("unique") is not True)
    cross_pa = db_tables.get("crossings", {}).get("columns", {}).get("pilot_area_id", {})
    check("crossings has non-null pilot_area_id FK -> pilot_areas.id",
          cross_pa.get("nullable") is False and cross_pa.get("fk") == "pilot_areas.id" and cross_pa.get("on_delete") == "RESTRICT")
    check("crossings uses composite UNIQUE (pilot_area_id, osm_node_id) without global unique",
          ["pilot_area_id", "osm_node_id"] in cross_uqs and db_tables.get("crossings", {}).get("columns", {}).get("osm_node_id", {}).get("unique") is not True)
    check("road_segments.wheelchair_access defaults to not_mapped",
          db_tables.get("road_segments", {}).get("columns", {}).get("wheelchair_access", {}).get("default") == "'not_mapped'")
    check("DB YAML defines deterministic segment keys and source_modified_at",
          "source_segment_key" in db_tables.get("road_segments", {}).get("columns", {}) and
          "source_ped_key" in db_tables.get("pedestrian_segments", {}).get("columns", {}) and
          "source_modified_at" in db_tables.get("infrastructure_observations", {}).get("columns", {}))

    ur_check = db_tables.get("user_reports", {}).get("columns", {}).get("status", {}).get("check", "")
    check("DB YAML user_reports status CHECK includes all 8 states", all(f"'{s}'" in ur_check for s in REPORT_STATES), ur_check)

    db_md = (root / "docs" / "architecture" / "DATABASE_DESIGN.md").read_text(encoding="utf-8")
    check("DATABASE_DESIGN.md includes ER diagram with optional crossings relationship, withdrawn status, and is_active filtering",
          "erDiagram" in db_md and "road_segments |o--o{ crossings" in db_md and "MultiLineString, 4326" in db_md and "'withdrawn'" in db_md and "'draft'" in db_md and "is_active = true" in db_md)
    check("DATABASE_DESIGN.md covers 26 tables, planned V6 migration, and soft-delete cleanup",
          "26 Tables" in db_md and "V6__notifications_and_devices.sql" in db_md and "Does NOT Fire" in db_md and "fcm_token_encrypted = NULL" in db_md)

    # --- Auth & Security Consistency (ALL authoritative auth docs) ---
    auth_md = (root / "docs" / "architecture" / "AUTHENTICATION_AND_AUTHORIZATION.md").read_text(encoding="utf-8")
    sec_md = (root / "docs" / "architecture" / "SECURITY_ARCHITECTURE.md").read_text(encoding="utf-8")
    tech_md = _strip_superseded_section((root / "docs" / "architecture" / "TECH_STACK_AND_AUTH_DECISIONS.md").read_text(encoding="utf-8"))
    jwt_skill = (root / ".agent" / "skills" / "streetlens-jwt-security" / "SKILL.md").read_text(encoding="utf-8")

    es256_hits = [name for name, txt in [
        ("AUTHENTICATION_AND_AUTHORIZATION.md", auth_md),
        ("SECURITY_ARCHITECTURE.md", sec_md),
        ("TECH_STACK_AND_AUTH_DECISIONS.md", tech_md),
    ] if "ES256" in txt]
    check("RS256-only across all authoritative auth docs (no active ES256)", len(es256_hits) == 0 and "RS256" in auth_md and "RS256" in sec_md and "RS256" in tech_md, str(es256_hits))
    check("JWT issuer & audience streetlens-api consistent", all("streetlens-api" in t for t in [auth_md, sec_md, tech_md, jwt_skill]))
    check("Email OTP uses HMAC-SHA-256 without active BCrypt contradiction", "HMAC-SHA-256" in auth_md and "HMAC-SHA-256" in tech_md and "BCrypt" not in auth_md and "BCrypt" not in tech_md)

    env_ex = root / ".env.example"
    if env_ex.exists():
        env_txt = env_ex.read_text(encoding="utf-8")
        active_env_lines = "\n".join(line for line in env_txt.splitlines() if not line.lstrip().startswith("#"))
        check(".env.example uses streetlens-api audience, RSA keys, and OTP_HMAC_SECRET",
              "JWT_AUDIENCE=streetlens-api" in active_env_lines and "JWT_ISSUER=streetlens-api" in active_env_lines and "OTP_HMAC_SECRET=" in active_env_lines and "ec-" not in active_env_lines.lower())
        stale_smtp = [k for k in ["SMTP_HOST", "SMTP_PORT", "SMTP_USERNAME", "SMTP_PASSWORD"] if k in active_env_lines]
        check(".env.example uses Brevo/FCM/Outbox placeholders with no generic SMTP_* keys",
              len(stale_smtp) == 0
              and all(k in active_env_lines for k in [
                  "BREVO_API_KEY=", "BREVO_QUOTA_TIMEZONE=", "OUTBOX_ENABLED=",
                  "DEVICE_TOKEN_HMAC_KEY=", "DEVICE_TOKEN_HMAC_KEY_VERSION=",
                  "DEVICE_TOKEN_ENCRYPTION_KEY=", "DEVICE_TOKEN_ENCRYPTION_KEY_VERSION=",
              ]),
              str(stale_smtp))
        tz_match = re.search(r"^BREVO_QUOTA_TIMEZONE=(.+)$", active_env_lines, re.MULTILINE)
        tz_val = tz_match.group(1).strip() if tz_match else ""
        check(".env.example does not hardcode an implicit BREVO_QUOTA_TIMEZONE=UTC default",
              bool(tz_val) and tz_val.upper() != "UTC" and "replace-with-" in tz_val.lower(),
              tz_val)

    # --- Product, API Parity, Journeys & Traceability ---
    prd_txt = (root / "docs" / "product" / "PRD.md").read_text(encoding="utf-8")
    mvp_txt = (root / "docs" / "product" / "MVP_SCOPE.md").read_text(encoding="utf-8")
    uj_txt = (root / "docs" / "product" / "USER_JOURNEYS.md").read_text(encoding="utf-8")
    trace_txt = (root / "docs" / "product" / "REQUIREMENT_TRACEABILITY_MATRIX.md").read_text(encoding="utf-8")
    api_md = (root / "docs" / "api" / "API_SPECIFICATION.md").read_text(encoding="utf-8")
    admin_api_md = (root / "docs" / "api" / "ADMIN_API_SPECIFICATION.md").read_text(encoding="utf-8")

    check("RPT-08 and RPT-09 defined in PRD", "**RPT-08:**" in prd_txt and "**RPT-09:**" in prd_txt)
    check("NOTIF-001, NOTIF-002, and EMAIL-001 defined in PRD", all(k in prd_txt for k in ["**NOTIF-001:**", "**NOTIF-002:**", "**EMAIL-001:**"]))
    check("RPT-08 and RPT-09 in traceability matrix", "| `RPT-08` |" in trace_txt and "| `RPT-09` |" in trace_txt and "`GEO-08`" in trace_txt)
    check("NOTIF-001, NOTIF-002, and EMAIL-001 in traceability matrix", all(k in trace_txt for k in ["`NOTIF-001`", "`NOTIF-002`", "`EMAIL-001`"]))
    post_mvp_line = next((ln for ln in mvp_txt.splitlines() if "Phase 2 (Post-MVP):" in ln), "")
    check("MVP_SCOPE includes MVP-11/MVP-12 and removes push notifications from Post-MVP",
          "**MVP-11**" in mvp_txt and "**MVP-12**" in mvp_txt and "push notification" not in post_mvp_line.lower(),
          post_mvp_line)
    ac_txt = (root / "docs" / "product" / "ACCEPTANCE_CRITERIA.md").read_text(encoding="utf-8")
    check("ACCEPTANCE_CRITERIA includes AC-09, AC-10, and AC-11", all(k in ac_txt for k in ["## AC-09:", "## AC-10:", "## AC-11:"]))
    check("RPT-09 in MVP_SCOPE and API_SPECIFICATION", "RPT-09" in mvp_txt and "RPT-09" in api_md and "/reports/{id}/withdraw" in api_md)
    check("API_SPECIFICATION documents NTF-01..NTF-08 and excludes RPT-09 withdrawal notifications",
          all(f"`NTF-0{i}`" in api_md for i in range(1, 9)) and "Self-initiated; UI confirms inline" in api_md)
    check("USER_JOURNEYS uses draft-first submit & prohibits pending edit", "RPT-08" in uj_txt and "RPT-09" in uj_txt and "may edit description/category or withdraw" not in uj_txt.lower())
    check("ADMIN_API_SPECIFICATION uses typed responses & UserRolesResponse", all(s in admin_api_md for s in ["PaginatedModerationReportsResponse", "PaginatedCollectionRunsResponse", "PaginatedAuditLogsResponse", "ModerationReportResponse", "UserRolesResponse"]))

    # --- Mobile UX, Admin UX & Data Quality ---
    ux_txt = (root / "docs" / "ux" / "MOBILE_SCREEN_SPECIFICATIONS.md").read_text(encoding="utf-8")
    admin_ux_txt = (root / "docs" / "ux" / "WEB_ADMIN_SCREEN_SPECIFICATIONS.md").read_text(encoding="utf-8")
    dq_txt = (root / "docs" / "data" / "DATA_QUALITY_RULES.md").read_text(encoding="utf-8")
    dc_txt = (root / "docs" / "data" / "DATA_COLLECTION_SPECIFICATION.md").read_text(encoding="utf-8")

    check("Mobile UX S-07/S-08/S-09 match OpenAPI & lifecycle", "approvedReports[]" in ux_txt and "ReportDetailResponse" in ux_txt and "wheelchairAccess" in ux_txt and "sourceModifiedAt" in ux_txt and "/reports/{id}/submit" in ux_txt and "/reports/{id}/withdraw" in ux_txt and "GEO-08" in ux_txt)
    check("WEB_ADMIN_SCREEN_SPECIFICATIONS.md has full screen specs (11 screens)", all(k in admin_ux_txt for k in ["Admin Login", "Moderator Dashboard", "Pending Report Queue", "Report Review", "Media Preview", "Collection Run History", "Data Quality Dashboard", "Audit Log Browser", "User Role Management"]))
    check("DATA_QUALITY_RULES separates evidence & freshness with 90/180 thresholds", "90 days" in dq_txt and "180 days" in dq_txt and "Freshness State" in dq_txt and "source_modified_at" in dq_txt and "outdated" not in dq_txt.lower())
    # Semantic check of active-only mapping coverage formula in DATA_QUALITY_RULES.md
    cov_section = dq_txt.split("**Mapping Coverage", 1)[1].split("**Crossing Count", 1)[0] if "**Mapping Coverage" in dq_txt and "**Crossing Count" in dq_txt else ""
    num_match = re.search(r"mapped_active_segments\s*=\s*([^\n`]+)", cov_section)
    den_match = re.search(r"total_active_segments\s*=\s*([^\n`]+)", cov_section)
    num_expr = num_match.group(1) if num_match else ""
    den_expr = den_match.group(1) if den_match else ""
    check("DATA_QUALITY_RULES active-only mapping coverage formula (numerator, denominator, zero-segment)",
          "road_segments.is_active = true" in num_expr
          and "roads.is_active = true" in num_expr
          and "roads.pilot_area_id = :pilot_area_id" in num_expr
          and "footpath_status IN ('present', 'absent')" in num_expr
          and "road_segments.is_active = true" in den_expr
          and "roads.is_active = true" in den_expr
          and "roads.pilot_area_id = :pilot_area_id" in den_expr
          and "NULLIF(total_active_segments, 0)" in cov_section
          and "0.00" in cov_section
          and "Data pending" in cov_section
          and "unknown" in cov_section
          and "never" in cov_section.lower(),
          f"num={num_expr!r} den={den_expr!r}")
    # OpenAPI <-> Markdown API specification parameter parity (defaults, bounds, enums)
    md_parity_issues = []
    def _line_for(md_text: str, marker: str) -> str:
        for ln in md_text.splitlines():
            if marker in ln:
                return ln
        return ""
    api_checks = [
        ("GEO-08", _line_for(api_md, "`GEO-08`"), ["page=0", "size=20", "sort=name,asc|name,desc", "page>=0", "size 1..50"]),
        ("GEO-03", _line_for(api_md, "`GEO-03`"), ["q=<min 2 chars>", "areaSlug=", "page=0", "size=20", "sort=name,asc|name,desc", "page>=0", "size 1..50"]),
        ("RPT-02", _line_for(api_md, "`RPT-02`"), ["page=0", "size=20", "page>=0", "size 1..50"]),
        ("MOD-01", _line_for(admin_api_md, "`MOD-01`"), ["status=pending", "page=0", "size=20", "page>=0", "size 1..50", "Non-draft only"]),
        ("ADM-01", _line_for(admin_api_md, "`ADM-01`"), ["page=0", "size=20", "page>=0", "size 1..50"]),
        ("ADM-02", _line_for(admin_api_md, "`ADM-02`"), ["areaSlug="]),
        ("ADM-03", _line_for(admin_api_md, "`ADM-03`"), ["page=0", "size=50", "page>=0", "size 1..50"]),
    ]
    for op_label, line, tokens in api_checks:
        missing_tok = [t for t in tokens if t not in line]
        if missing_tok:
            md_parity_issues.append(f"{op_label}: missing {missing_tok}")
    mod01_line = _line_for(admin_api_md, "`MOD-01`")
    for s in NON_DRAFT_REPORT_STATES:
        if s not in mod01_line:
            md_parity_issues.append(f"MOD-01 missing non-draft state {s}")
    mod01_enum_m = re.search(r"non-draft only:\s*`([^`]+)`", mod01_line)
    if not mod01_enum_m or "draft" in mod01_enum_m.group(1).split("\\|"):
        md_parity_issues.append(f"MOD-01 status enum invalid or includes draft: {mod01_enum_m.group(1) if mod01_enum_m else None}")
    check("Markdown API specs match OpenAPI query parameters, defaults, bounds, and enums", len(md_parity_issues) == 0, str(md_parity_issues))
    check("DATA_COLLECTION_SPECIFICATION covers all 12 OSM tags, sidewalk:left/right, and idempotency keys", all(tag in dc_txt for tag in ["highway", "footway", "sidewalk", "sidewalk:left", "sidewalk:right", "surface", "width", "kerb", "tactile_paving", "lit", "wheelchair", "crossing", "smoothness", "incline", "source_segment_key", "source_ped_key", "geom_hash12"]))
    check("DATA_COLLECTION_SPECIFICATION scopes segment key by pilot_area_slug & handles collisions",
          "osm:{pilot_area_slug}:{osm_way_id}:seg:{geom_hash12}" in dc_txt and ":c2" in dc_txt and "lexicographically smallest `slug`" in dc_txt)
    sb_match = re.search(r"Shared-Boundary Road Ownership:\*\*([^\n]+)", dc_txt)
    check("DATA_COLLECTION_SPECIFICATION handles GeometryCollection, empty/0D touches, and deterministic shared-boundary road ownership",
          "GeometryCollection" in dc_txt and "Empty or zero-dimensional" in dc_txt and bool(sb_match and "lexicographically smallest `slug`" in sb_match.group(1)))
    df_txt = (root / "docs" / "architecture" / "DATA_FLOW_AND_INTEGRATION.md").read_text(encoding="utf-8")
    geo_skill_txt = (root / ".agent" / "skills" / "streetlens-geospatial-data" / "SKILL.md").read_text(encoding="utf-8")
    bad_clip_hits = [name for name, txt in [
        ("DATA_COLLECTION_SPECIFICATION.md", dc_txt),
        ("DATA_FLOW_AND_INTEGRATION.md", df_txt),
        ("streetlens-geospatial-data/SKILL.md", geo_skill_txt),
    ] if re.search(r"shapely\.intersection\([^)]*\.boundary\b", txt)]
    check("Polygon clipping uses full 2D pilot_area_polygon (never .boundary perimeter)",
          len(bad_clip_hits) == 0 and all("shapely.intersection(road_geom, pilot_area_polygon)" in t for t in [dc_txt, df_txt, geo_skill_txt]) and "1D perimeter ring" in dc_txt,
          str(bad_clip_hits))
    check("DATA_COLLECTION_SPECIFICATION requires complete snapshot before deactivation (incl. Overpass remark & skipped_invalid_count)",
          "complete, successfully validated snapshot" in dc_txt and "Four mandatory conditions" in dc_txt and "Overpass timeout" in dc_txt and "HTTP `429`" in dc_txt and "truncated response" in dc_txt and 'error/timeout/memory/runtime `"remark"`' in dc_txt and "skipped_invalid_count == 0" in dc_txt)
    check("DATABASE_DESIGN, DATA_FLOW, and skills align on composite UNIQUE pilot-area ownership",
          "UNIQUE (pilot_area_id, osm_way_id)" in db_md and
          "UNIQUE (pilot_area_id, osm_node_id)" in db_md and
          "UNIQUE (pilot_area_id, osm_way_id)" in (root / "docs" / "architecture" / "DATA_FLOW_AND_INTEGRATION.md").read_text(encoding="utf-8") and
          "UNIQUE (pilot_area_id, osm_way_id)" in (root / ".agent" / "skills" / "streetlens-geospatial-data" / "SKILL.md").read_text(encoding="utf-8") and
          "UNIQUE (pilot_area_id, osm_way_id)" in (root / ".agent" / "skills" / "streetlens-neon-postgres" / "SKILL.md").read_text(encoding="utf-8"))
    check("DATA_COLLECTION_SPECIFICATION normalizes wheelchair=limited to unknown (not conflicting)", "limited` -> `wheelchair_access='limited'`, `accessibility_status='unknown'`" in dc_txt and "limited` -> `conflicting`" not in dc_txt)
    check("Auth permission matrix marks GET /reports/{id} owner-only for moderators/admins", "Owner only (use `MOD-02` for review)" in auth_md)
    check("SECURITY_ARCHITECTURE keeps RPT-03 owner-only and routes moderator review through MOD-02",
          "GET /api/v1/reports/{id}" in sec_md and "owner-only" in sec_md.lower() and "GET /api/v1/moderation/reports/{id}" in sec_md and "MOD-02" in sec_md and "unless the caller holds" not in sec_md.lower())
    crossing_metric_match = re.search(r"Crossing Count \(`mapped_crossing_count`\):\*\*([^\n]+)", dq_txt)
    crossing_metric_line = crossing_metric_match.group(1) if crossing_metric_match else ""
    check("DATA_QUALITY_RULES mapped_crossing_count uses direct pilot_area_id and is_active = true",
          bool(crossing_metric_line) and "is_active = true" in crossing_metric_line and "pilot_area_id" in crossing_metric_line and "road_segment_id IS NULL" in crossing_metric_line and "associated with roads" not in crossing_metric_line.lower(),
          crossing_metric_line)
    roadmap_txt = (root / "docs" / "implementation" / "IMPLEMENTATION_ROADMAP.md").read_text(encoding="utf-8")
    check("IMPLEMENTATION_ROADMAP references SEC-01..SEC-22 and keeps Phase 3 blocked",
          "SEC-01" in roadmap_txt and "SEC-22" in roadmap_txt and "SEC-08" not in roadmap_txt and "SEC-13" not in roadmap_txt and "Phase 3" in roadmap_txt and "BLOCKED" in roadmap_txt)
    dep_txt = (root / "docs" / "architecture" / "DEPLOYMENT_AND_OPERATIONS.md").read_text(encoding="utf-8")
    check("DEPLOYMENT_AND_OPERATIONS selects OCI Always Free A1 candidate and rejects Render",
          "OCI" in dep_txt and "ap-hyderabad-1" in dep_txt and "Render is rejected" in dep_txt)
    required_official_urls = [
        "https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm",
        "https://developers.brevo.com/reference/send-transac-email",
        "https://developers.brevo.com/docs/api-limits",
        "https://developers.brevo.com/docs/how-it-works",
        "https://developers.brevo.com/docs/heterogenous-versions-batch-emails",
        "https://help.brevo.com/hc/en-us/articles/8292912279954-Add-or-remove-emails-from-your-plan",
        "https://help.brevo.com/hc/en-us/articles/12163873383186-Authenticate-your-domain-with-Brevo-Brevo-code-DKIM-DMARC",
        "https://help.brevo.com/hc/en-us/articles/4415743225746-Configure-a-custom-retention-period-for-your-transactional-logs-and-email-previews",
        "https://help.brevo.com/hc/en-us/articles/209467485-Create-and-manage-your-API-keys",
        "https://firebase.google.com/docs/cloud-messaging/send-message",
        "https://firebase.google.com/docs/cloud-messaging/flutter/receive",
        "https://www.meity.gov.in/data-protection/dpdp-rules-2025",
        "https://www.cert-in.org.in/PDF/CERT-In_Directions_70B_28.04.2022.pdf",
    ]
    missing_urls = [u for u in required_official_urls if u not in dep_txt]
    wrong_brevo_api_key_line = any(
        "209467485" in ln and any(bad in ln.lower() for bad in ["quota", "300/day", "dkim", "dmarc", "retention"])
        for ln in dep_txt.splitlines()
    )
    check("DEPLOYMENT_AND_OPERATIONS includes accurate direct official provider and regulatory source URLs",
          "Official Provider & Regulatory Source References" in dep_txt
          and len(missing_urls) == 0
          and not wrong_brevo_api_key_line,
          f"missing={missing_urls} wrong_209467485={wrong_brevo_api_key_line}")
    stale_ret_docs = [
        name for name, txt in [("DEPLOYMENT_AND_OPERATIONS.md", dep_txt), ("SECURITY_ARCHITECTURE.md", sec_md)]
        if re.search(r"1[–-]12\s*months", txt, re.I)
    ]
    check("Brevo transactional log retention consistently states 1-24 months, default indefinite, and non-automatic legal compliance",
          len(stale_ret_docs) == 0
          and "1–24 months" in dep_txt and "1–24 months" in sec_md
          and "indefinite" in dep_txt.lower() and "indefinite" in sec_md.lower()
          and "does not by itself establish gdpr or dpdp compliance" in dep_txt.lower(),
          str(stale_ret_docs))
    logout_req_props = schemas.get("LogoutRequest", {}).get("properties", {})
    logout_desc = paths.get("/auth/logout", {}).get("post", {}).get("description", "")
    logout_all_desc = paths.get("/auth/logout-all", {}).get("post", {}).get("description", "")
    check("OpenAPI LogoutRequest and logout/logout-all enforce atomic device revocation",
          "deviceRegistrationId" in logout_req_props
          and "fcm_token_hash" in logout_desc and "fcm_token_encrypted" in logout_desc
          and "fcm_token_hash" in logout_all_desc and "notification_preferences" in logout_all_desc)
    check("DATA_FLOW_AND_INTEGRATION enforces permission_status=='granted' and 3-stage worker semantics",
          "device_registrations.permission_status == 'granted'" in df_txt
          and "NO lease columns" in df_txt
          and "quota_reserved_date" in df_txt
          and "ambiguous timeouts" in df_txt.lower()
          and "do **not** claim exactly-once" in df_txt.lower())
    check("SECURITY_ARCHITECTURE documents independent HMAC/encryption key rotation, rotation concurrency lock, and Brevo ambiguous-timeout retention",
          "hmac_key_version" in sec_md and "encryption_key_version" in sec_md
          and "pg_advisory_xact_lock(DEVICE_REG_ROTATION_LOCK_ID)" in sec_md
          and "ambiguous timeouts" in sec_md.lower()
          and "BREVO_QUOTA_TIMEZONE" in sec_md
          and "fail-fast startup validation" in sec_md.lower()
          and "permission_status == 'granted'" in sec_md)
    sec_matrix_txt = (root / "docs" / "testing" / "SECURITY_TEST_MATRIX.md").read_text(encoding="utf-8")
    e2e_txt = (root / "docs" / "testing" / "END_TO_END_SCENARIOS.md").read_text(encoding="utf-8")
    check("Offline logout recovery workflow uses pending_device_cleanup and deleteToken() without falsely claiming remote revocation",
          "pending_device_cleanup" in auth_md
          and "FirebaseMessaging.instance.deleteToken()" in auth_md
          and "pending_device_cleanup" in ux_txt
          and "deleteToken()" in ux_txt
          and "never claim remote revocation" in ux_txt.lower()
          and "SEC-21" in sec_matrix_txt
          and "SEC-22" in sec_matrix_txt)

    # Logout delivery-race semantics: reject absolute zero-push claims & FCM recall claims; require 5 states
    logout_race_docs = [
        ("SECURITY_ARCHITECTURE.md", sec_md),
        ("AUTHENTICATION_AND_AUTHORIZATION.md", auth_md),
        ("SECURITY_TEST_MATRIX.md", sec_matrix_txt),
        ("END_TO_END_SCENARIOS.md", e2e_txt),
        ("MOBILE_SCREEN_SPECIFICATIONS.md", ux_txt),
        ("API_SPECIFICATION.md", api_md),
    ]
    abs_zero_hits = [
        name for name, txt in logout_race_docs
        if re.search(r"guarantees?\s+zero\s+old-account\s+pushes|zero\s+old-account\s+pushes\s+arrive|zero\s+pushes\s+after\s+logout", txt, re.I)
    ]
    recall_claim_hits = [
        name for name, txt in logout_race_docs
        if re.search(r"accepted\s+(?:fcm\s+)?messages?\s+can\s+be\s+recalled|recall(?:ing)?\s+(?:already[- ])?accepted\s+fcm", txt, re.I)
    ]
    check("No absolute zero-push guarantee or FCM-accepted recall claims after logout",
          len(abs_zero_hits) == 0 and len(recall_claim_hits) == 0,
          f"abs_zero={abs_zero_hits} recall={recall_claim_hits}")

    required_race_states = [
        "Pending delivery",
        "Claimed but not yet sent",
        "already in flight",
        "already accepted by FCM",
        "Future delivery attempts",
    ]
    missing_race_states = [s for s in required_race_states if s.lower() not in sec_md.lower()]
    check("SECURITY_ARCHITECTURE defines all 5 logout delivery-race states and DB/HTTP boundary",
          len(missing_race_states) == 0
          and "cannot** atomically revoke a device and cancel an external http request" in sec_md.lower()
          and "cannot be recalled" in sec_md.lower()
          and "already-in-flight" in sec_matrix_txt.lower()
          and "already accepted by fcm" in sec_matrix_txt.lower()
          and "claimed but not yet sent" in sec_matrix_txt.lower(),
          str(missing_race_states))
    fb_skill_txt = (root / ".agent" / "skills" / "streetlens-firebase-auth" / "SKILL.md").read_text(encoding="utf-8")
    check("SECURITY_ARCHITECTURE and firebase-auth skill preserve UNREGISTERED vs INVALID_ARGUMENT rule",
          all("UNREGISTERED" in t and "INVALID_ARGUMENT" in t for t in [sec_md, fb_skill_txt]))
    prd_report_txt = (root / "docs" / "implementation" / "PRD_COMPLETION_REPORT.md").read_text(encoding="utf-8")
    check("PRD_COMPLETION_REPORT carries explicit HISTORICAL / SUPERSEDED notice",
          "HISTORICAL / SUPERSEDED (NON-AUTHORITATIVE)" in prd_report_txt and "Firebase" in prd_report_txt and "Neon PostgreSQL" in prd_report_txt)

    # --- Legacy Architecture Prohibition ---
    active_stack_docs = [
        ("AGENTS.md", root / "AGENTS.md"),
        ("USER_JOURNEYS.md", root / "docs" / "product" / "USER_JOURNEYS.md"),
        ("DEPLOYMENT_AND_OPERATIONS.md", root / "docs" / "architecture" / "DEPLOYMENT_AND_OPERATIONS.md"),
        ("ENVIRONMENT_SETUP.md", root / "docs" / "implementation" / "ENVIRONMENT_SETUP.md"),
    ]
    legacy_hits = []
    for label, path in active_stack_docs:
        txt = path.read_text(encoding="utf-8")
        if label == "AGENTS.md":
            # AGENTS.md explicitly lists prohibited technologies in section 3; skip "Prohibited:" line
            txt = "\n".join(line for line in txt.splitlines() if "Prohibited:" not in line)
        if re.search(r"\b(Supabase|Fastify|supabase_jwt|auth\.users)\b", txt):
            legacy_hits.append(label)
    check("No active Supabase/Fastify instructions in authoritative docs", len(legacy_hits) == 0, str(legacy_hits))

    # --- Agent Skills & Phase 3 Gate ---
    skill_paths = sorted((root / ".agent" / "skills").glob("*/SKILL.md"))
    skill_names = [p.parent.name for p in skill_paths]
    check("All 13 required authoritative skills present", all(s in skill_names for s in REQUIRED_SKILLS), f"found={len(skill_names)}")
    check("No legacy duplicate skills in docs/agent-skills", len(list((root / "docs" / "agent-skills").glob("*/SKILL.md"))) == 0)

    bad_skills = []
    for p in skill_paths:
        txt = p.read_text(encoding="utf-8")
        if not txt.startswith("---\n"):
            bad_skills.append(f"{p.parent.name}: missing YAML frontmatter")
            continue
        fm_end = txt.find("\n---\n", 4)
        fm = yaml.safe_load(txt[4:fm_end]) if fm_end != -1 else {}
        if not fm or not fm.get("name") or not fm.get("description"):
            bad_skills.append(f"{p.parent.name}: invalid frontmatter")
        missing_sec_hdrs = [h for h in REQUIRED_SKILL_SECTIONS if h not in txt]
        if missing_sec_hdrs:
            bad_skills.append(f"{p.parent.name}: missing {missing_sec_hdrs}")
    check("All 13 skills have valid frontmatter and required sections", len(bad_skills) == 0, str(bad_skills))

    agents_txt = (root / "AGENTS.md").read_text(encoding="utf-8")
    check("AGENTS.md explicitly blocks Phase 3 / P3-2+ awaiting product-owner approval", bool(re.search(r"(Phase 3|P3-2)\b[^\n]*\bBLOCKED\b", agents_txt)) and "product-owner approval" in agents_txt)

    skill_index_txt = (root / "docs" / "architecture" / "AGENT_SKILL_INDEX.md").read_text(encoding="utf-8")
    indexed_skills = re.findall(r"`(streetlens-[a-z-]+)`", skill_index_txt)
    missing_indexed = sorted(set(s for s in indexed_skills if not (root / ".agent" / "skills" / s / "SKILL.md").exists()))
    check("AGENT_SKILL_INDEX references only existing .agent/skills entries", len(indexed_skills) >= 13 and len(missing_indexed) == 0, str(missing_indexed))

    sql_files = [str(p.relative_to(root)) for p in root.rglob("*.sql") if "target" not in p.parts]
    allowed_backend_sql = all(p.replace("\\", "/").startswith("apps/backend/src/main/resources/db/migration/") for p in sql_files)
    unapproved_dirs = [d for d in ["apps/mobile", "apps/admin", "data-pipeline"] if (root / d).exists()]
    check("Only explicitly approved Phase 3 scope (apps/backend & Flyway migrations) exists",
          allowed_backend_sql and len(unapproved_dirs) == 0,
          f"sql={sql_files} unapproved_dirs={unapproved_dirs}")
    check("P3-0 contracts present (ADM-05 /admin/users, RPT-10 delete media, GEO-07 0.15 deg bbox cap)",
          "/admin/users" in paths and "get" in paths["/admin/users"]
          and "/reports/{id}/media/{mediaId}" in paths and "delete" in paths["/reports/{id}/media/{mediaId}"]
          and "0.15" in paths.get("/map/geojson", {}).get("get", {}).get("description", ""))

    pom_path = root / "apps" / "backend" / "pom.xml"
    pom_txt = pom_path.read_text(encoding="utf-8") if pom_path.exists() else ""
    check("apps/backend/pom.xml configures maven-failsafe-plugin for integration-test and verify",
          "maven-failsafe-plugin" in pom_txt
          and "<goal>integration-test</goal>" in pom_txt
          and "<goal>verify</goal>" in pom_txt)

    gi_path = root / ".gitignore"
    gi_lines = [ln.strip() for ln in gi_path.read_text(encoding="utf-8").splitlines()] if gi_path.exists() else []
    check(".gitignore excludes Maven target/ build artifacts",
          "target/" in gi_lines or "apps/backend/target/" in gi_lines)

    print(f"\nTotal checks: {checks} | Failures: {len(failures)}")
    return checks, failures

if __name__ == "__main__":
    _, failures = run_validation()
    if failures:
        sys.exit(1)
