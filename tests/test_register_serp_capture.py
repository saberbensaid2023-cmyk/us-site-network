"""Tests for private local Google SERP capture registration."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "register_serp_capture.py"
SPEC = importlib.util.spec_from_file_location("register_serp_capture", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RegisterSerpCaptureTests(unittest.TestCase):
    def test_registers_png_and_returns_reproducible_sha256_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "manual-google.png"
            payload = b"\x89PNG\r\n\x1a\n" + b"test-image-bytes"
            source.write_bytes(payload)
            result = MODULE.register_capture(
                source, root / "private-evidence", "roofing calculator", 3,
                "https://competitor.example/calculator", "2026-12-30",
                "2026-12-30T10:00:00Z",
            )
            archived = root / "private-evidence" / result["serp_capture"]["relative_path"]
            self.assertTrue(archived.is_file())
            self.assertEqual(result["serp_capture"]["sha256"], MODULE.hashlib.sha256(payload).hexdigest())
            self.assertEqual(result["serp_capture"]["media_type"], "image/png")
            self.assertEqual(result["serp_capture"]["capture_method"], "manual_browser_screenshot")
            self.assertEqual(archived.read_bytes(), payload)

    def test_rejects_mismatched_file_signature(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "fake.png"
            source.write_bytes(b"not-a-png")
            with self.assertRaisesRegex(ValueError, "signature"):
                MODULE.register_capture(source, root / "archive", "query", 1,
                    "https://example.com", "2026-12-30", "2026-12-30T10:00:00Z")

    def test_rejects_invalid_position_and_non_http_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "capture.png"
            source.write_bytes(b"\x89PNG\r\n\x1a\ncontent")
            with self.assertRaisesRegex(ValueError, "position"):
                MODULE.register_capture(source, root / "archive", "query", 11,
                    "https://example.com", "2026-12-30")
            with self.assertRaisesRegex(ValueError, "HTTP"):
                MODULE.register_capture(source, root / "archive", "query", 1,
                    "javascript:alert(1)", "2026-12-30")


if __name__ == "__main__":
    unittest.main()
