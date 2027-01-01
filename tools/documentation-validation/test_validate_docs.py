import shutil
import tempfile
import unittest
from pathlib import Path
from validate_docs import ROOT, run_validation

class TestDocumentationValidator(unittest.TestCase):
    def test_current_repository_passes(self):
        checks, failures = run_validation(ROOT)
        self.assertGreaterEqual(checks, 12)
        self.assertEqual(failures, [])

    def test_detects_missing_geo08_sort_param(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            shutil.copytree(ROOT / "docs", tmp_root / "docs")
            shutil.copytree(ROOT / ".agent", tmp_root / ".agent")
            shutil.copy2(ROOT / "AGENTS.md", tmp_root / "AGENTS.md")
            openapi = tmp_root / "docs" / "api" / "openapi.yaml"
            openapi.write_text(openapi.read_text(encoding="utf-8").replace("name: sort", "name: removed_sort"), encoding="utf-8")
            _, failures = run_validation(tmp_root)
            self.assertTrue(any("GEO-08" in f for f in failures))

if __name__ == "__main__":
    unittest.main()
