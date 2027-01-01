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
        self.assertGreaterEqual(checks, 19)
        self.assertEqual(failures, [])

    def test_detects_missing_geo08_sort_param(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "api" / "openapi.yaml"
            p.write_text(p.read_text(encoding="utf-8").replace("name: sort", "name: removed_sort"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("GEO-08" in f for f in failures))

    def test_detects_es256_contradiction(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "architecture" / "AUTHENTICATION_AND_AUTHORIZATION.md"
            p.write_text(p.read_text(encoding="utf-8").replace("RS256", "RS256/ES256"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("ES256" in f for f in failures))

    def test_detects_missing_traceability_geo08(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = self._copy_repo(tmp)
            p = tmp_root / "docs" / "product" / "REQUIREMENT_TRACEABILITY_MATRIX.md"
            p.write_text(p.read_text(encoding="utf-8").replace("GEO-08", "GEO-99"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("Traceability" in f for f in failures))

if __name__ == "__main__":
    unittest.main()
