import pathlib
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
OPENAPI_PATH = ROOT / "docs" / "api" / "openapi.yaml"

def main():
    data = yaml.safe_load(OPENAPI_PATH.read_text(encoding="utf-8"))
    assert data.get("openapi") == "3.0.3", "Invalid OpenAPI version"
    paths = data.get("paths", {})
    op_ids = []
    for path, methods in paths.items():
        for method, op in methods.items():
            op_id = op.get("operationId")
            assert op_id, f"Missing operationId for {method} {path}"
            assert op_id not in op_ids, f"Duplicate operationId: {op_id}"
            op_ids.append(op_id)
    skills = list((ROOT / ".agent" / "skills").glob("*/SKILL.md"))
    print(f"PASS: OpenAPI {data['openapi']} | Paths: {len(paths)} | Operations: {len(op_ids)} | Skills: {len(skills)}")

if __name__ == "__main__":
    main()
