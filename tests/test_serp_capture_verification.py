"""Tests for fail-closed private Google SERP capture verification."""
import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "finalize_evidence_review.py"
SPEC = importlib.util.spec_from_file_location("finalize_evidence_review_capture_tests", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SerpCaptureVerificationTests(unittest.TestCase):
    def make_report(self, relative_path, digest):
        return {"sources": [{"citations": [{
            "evidence_role": "google_serp",
            "serp_capture": {
                "relative_path": relative_path,
                "sha256": digest,
                "captured_at_utc": "2026-12-30T10:00:00Z",
                "capture_method": "manual_browser_screenshot",
                "media_type": "image/png",
            },
        }]}]}

    def test_requires_capture_root_for_google_serp(self):
        report = self.make_report("captures/a.png", "a" * 64)
        errors = MODULE.verify_capture_files(report, None)
        self.assertTrue(any("--capture-root is required" in error for error in errors))

    def test_verifies_existing_capture_sha256(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = b"\\x89PNG\\r\\n\\x1a\\n" + b"private capture test"
            target = root / "captures" / "a.png"
            target.parent.mkdir()
            target.write_bytes(payload)
            report = self.make_report("captures/a.png", hashlib.sha256(payload).hexdigest())
            self.assertEqual(MODULE.verify_capture_files(report, root), [])

    def test_rejects_hash_mismatch_and_path_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "captures" / "a.png"
            target.parent.mkdir()
            target.write_bytes(b"capture")
            wrong = self.make_report("captures/a.png", "0" * 64)
            self.assertTrue(any("SHA-256 does not match" in e for e in MODULE.verify_capture_files(wrong, root)))
            traversal = self.make_report("../outside.png", "a" * 64)
            self.assertTrue(any("unsafe capture path" in e for e in MODULE.verify_capture_files(traversal, root)))


if __name__ == "__main__":
    unittest.main()
