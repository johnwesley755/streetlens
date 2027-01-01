import pathlib
import re
import sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
OPENAPI_PATH = ROOT / "docs" / "api" / "openapi.yaml"

REQUIRED_SKILLS = [
    "streetlens-core", "streetlens-springboot-backend", "streetlens-flutter-mobile",
    "streetlens-firebase-auth", "streetlens-jwt-security", "streetlens-neon-postgres",
    "streetlens-cloudinary", "streetlens-api-contract", "streetlens-geospatial-data",
    "streetlens-security-privacy", "streetlens-testing", "streetlens-admin-web",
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

    check("All 39+ operations have unique operationId", len(dup_ops) == 0 and len(op_ids) >= 39, f"count={len(op_ids)}, dups={dup_ops}")
    check("All operations have summary, description, tags", len(missing_meta) == 0, str(missing_meta))
    check("Protected operations declare x-required-roles", len(missing_sec) == 0, str(missing_sec))
    check("Protected operations declare 401 and 403", len(missing_401_403) == 0, str(missing_401_403))

    geo08 = paths.get("/areas/{slug}/streets", {}).get("get", {})
    geo08_params = [p.get("name") for p in geo08.get("parameters", [])]
    check("GEO-08 /areas/{slug}/streets has sort parameter", "sort" in geo08_params, str(geo08_params))

    skills = [p.parent.name for p in (root / ".agent" / "skills").glob("*/SKILL.md")]
    check("All 12 required authoritative skills present", all(s in skills for s in REQUIRED_SKILLS))
    check("No legacy duplicate skills in docs/agent-skills", len(list((root / "docs" / "agent-skills").glob("*/SKILL.md"))) == 0)

    agents_txt = (root / "AGENTS.md").read_text(encoding="utf-8")
    check("AGENTS.md Phase 2.3 status", "Phase 2.3 complete — awaiting product-owner approval." in agents_txt)

    cmd_txt = (root / "docs" / "implementation" / "COMMAND_REFERENCE.md").read_text(encoding="utf-8")
    check("COMMAND_REFERENCE uses Maven for backend", "mvnw.cmd" in cmd_txt)

    env_txt = (root / "docs" / "implementation" / "ENVIRONMENT_SETUP.md").read_text(encoding="utf-8")
    check("ENVIRONMENT_SETUP does not instruct Supabase", "Supabase" not in env_txt)

    web_admin_spec = root / "docs" / "ux" / "WEB_ADMIN_SCREEN_SPECIFICATIONS.md"
    check("WEB_ADMIN_SCREEN_SPECIFICATIONS.md exists", web_admin_spec.exists())

    tech_txt = (root / "docs" / "architecture" / "TECH_STACK_AND_AUTH_DECISIONS.md").read_text(encoding="utf-8")
    check("JWT audience is streetlens-api", "aud=streetlens-api" in tech_txt)

    print(f"\nTotal checks: {checks} | Failures: {len(failures)}")
    return checks, failures

if __name__ == "__main__":
    _, failures = run_validation()
    if failures:
        sys.exit(1)
