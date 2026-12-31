from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WasherLeakStaticAuditTests(unittest.TestCase):
    def test_dependency_free_site_audit_passes_for_all_pages(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "audit_washer_leak.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Audited 14 pages; 0 errors.", result.stdout)


if __name__ == "__main__":
    unittest.main()
