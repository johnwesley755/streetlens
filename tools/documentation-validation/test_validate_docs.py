import shutil
import tempfile
import unittest
from pathlib import Path
from validate_docs import ROOT, run_validation

class TestDocumentationValidator(unittest.TestCase):
    def _copy_repo(self, tmp: str) -> Path:
        tmp_root = Path(tmp)
        shutil.copytree(ROOT / "docs", tmp_root / "docs")
        shutil.copytree(ROOT / ".agent", tmp_root / ".agent")
        shutil.copy2(ROOT / "AGENTS.md", tmp_root / "AGENTS.md")
        return tmp_root

    def test_current_repository_passes(self):
        checks, failures = run_validation(ROOT)
        self.assertGreaterEqual(checks, 22)
        self.assertEqual(failures, [])

    def test_detects_missing_geo08_sort_param(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "api" / "openapi.yaml"
            p.write_text(p.read_text(encoding="utf-8").replace("name: sort", "name: removed_sort"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("GEO-08" in f for f in failures))

    def test_detects_missing_db_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "architecture" / "database-schema-reference.yaml"
            p.write_text(p.read_text(encoding="utf-8").replace("audit_logs:", "removed_logs:"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("19 required tables" in f for f in failures))

    def test_detects_es256_contradiction(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "architecture" / "SECURITY_ARCHITECTURE.md"
            p.write_text(p.read_text(encoding="utf-8").replace("RS256", "RS256/ES256"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("ES256" in f for f in failures))

    def test_detects_missing_report_submit_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "api" / "openapi.yaml"
            p.write_text(p.read_text(encoding="utf-8").replace("/reports/{id}/submit", "/reports/{id}/removed"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("/reports/{id}/submit" in f for f in failures))

    def test_detects_missing_user_roles_response(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "api" / "openapi.yaml"
            p.write_text(p.read_text(encoding="utf-8").replace("UserRolesResponse:", "RemovedRolesResponse:"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("UserRolesResponse" in f for f in failures))

    def test_detects_missing_cloudinary_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / ".agent" / "skills" / "streetlens-cloudinary" / "SKILL.md"
            p.write_text(p.read_text(encoding="utf-8").replace("independently verifies", "trusts client"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("Cloudinary" in f for f in failures))

    def test_detects_optional_reject_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "api" / "openapi.yaml"
            p.write_text(p.read_text(encoding="utf-8").replace("required: [reason]", "required: []"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("RejectReportRequest" in f for f in failures))

    def test_detects_missing_s08_submit_step(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "ux" / "MOBILE_SCREEN_SPECIFICATIONS.md"
            p.write_text(p.read_text(encoding="utf-8").replace("/reports/:id/submit", "/reports"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("S-08" in f for f in failures))

    def test_detects_missing_withdraw_endpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "api" / "openapi.yaml"
            p.write_text(p.read_text(encoding="utf-8").replace("/reports/{id}/withdraw", "/reports/{id}/removed"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("/reports/{id}/withdraw" in f for f in failures))

if __name__ == "__main__":
    unittest.main()
