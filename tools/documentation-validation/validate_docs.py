import pathlib
import re
import sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
OPENAPI_PATH = ROOT / "docs" / "api" / "openapi.yaml"

REQUIRED_SCHEMAS = [
    "ErrorResponse", "ValidationErrorResponse", "AuthTokensResponse",
    "UserProfileResponse", "PilotAreaResponse", "StreetResponse",
    "RoadSegmentResponse", "PedestrianSegmentResponse", "CrossingResponse",
    "GeoJsonFeatureCollection", "ReportCreateRequest", "ReportUpdateRequest",
    "ReportResponse", "ReportMediaSignResponse", "ReportMediaConfirmRequest",
    "ModerationReportResponse", "CollectionRunResponse",
    "DataQualityMetricsResponse", "AuditLogResponse", "PaginatedResponse",
]

def main():
    failures = []
    checks = 0

    def check(name, cond, detail=""):
        nonlocal checks
        checks += 1
        if cond:
            print(f"[PASS] {name}")
        else:
            print(f"[FAIL] {name}: {detail}")
            failures.append(f"{name}: {detail}")

    data = yaml.safe_load(OPENAPI_PATH.read_text(encoding="utf-8"))
    check("OpenAPI 3.0.3 version", data.get("openapi") == "3.0.3", str(data.get("openapi")))

    paths = data.get("paths", {})
    schemas = data.get("components", {}).get("schemas", {})
    check("All 20 required DTO schemas present", all(s in schemas for s in REQUIRED_SCHEMAS),
          f"Missing: {[s for s in REQUIRED_SCHEMAS if s not in schemas]}")

    op_ids = []
    dup_ops = []
    missing_resp = []
    for path, methods in paths.items():
        for method, op in methods.items():
            op_id = op.get("operationId")
            if not op_id or op_id in op_ids:
                dup_ops.append(f"{method} {path} ({op_id})")
            else:
                op_ids.append(op_id)
            if not op.get("responses"):
                missing_resp.append(f"{method} {path}")

    check("Unique operationIds", len(dup_ops) == 0, str(dup_ops))
    check("All operations have responses", len(missing_resp) == 0, str(missing_resp))

    skills = list((ROOT / ".agent" / "skills").glob("*/SKILL.md"))
    legacy_skills = list((ROOT / "docs" / "agent-skills").glob("*/SKILL.md"))
    check("Authoritative .agent/skills count == 11", len(skills) == 11, f"Found {len(skills)}")
    check("No legacy duplicate skills in docs/agent-skills", len(legacy_skills) == 0, f"Found {len(legacy_skills)}")

    agents_txt = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    check("AGENTS.md Phase 2.3 status", "Phase 2.3 complete — awaiting product-owner approval." in agents_txt)

    obsolete = []
    for p in list((ROOT / ".agent" / "skills").glob("*/SKILL.md")) + [ROOT / "AGENTS.md"]:
        txt = p.read_text(encoding="utf-8")
        if re.search(r"\b(Fastify|Supabase|supabase_jwt|auth\.users)\b", txt):
            obsolete.append(str(p.relative_to(ROOT)))
    check("No obsolete Fastify/Supabase in active skills or AGENTS.md", len(obsolete) == 0, str(obsolete))

    print(f"\nTotal checks: {checks} | Failures: {len(failures)}")
    if failures:
        sys.exit(1)

if __name__ == "__main__":
    main()
