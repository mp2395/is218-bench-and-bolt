import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from main import inquiry_fields, save


class BenchAndBoltTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "queue.json"

    def run_app(self, *answers):
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("main.py")), "--data", str(self.path)],
            input="\n".join((*answers, "")), capture_output=True, text=True, timeout=5,
        )

    def create(self):
        return self.run_app("1", "TEST-001", "city", "Brake rubbing", "Monday", "5")

    def test_save_queue_and_restart(self):
        self.assertIn("Inquiry #1 saved", self.create().stdout)
        reopened = self.run_app("2", "3", "1", "5").stdout
        self.assertEqual(reopened.count("#1 | TEST-001 | city | Pending review"), 2)
        self.assertIn("Preferred day (preference only): Monday", reopened)

    def test_invalid_intake_does_not_store(self):
        result = self.run_app("1", "TEST-001", "city", " ", "Monday", "2", "5")
        self.assertIn("Problem must contain", result.stdout)
        self.assertIn("No inquiries yet.", result.stdout)
        self.assertFalse(self.path.exists())

    def test_validation_boundaries(self):
        self.assertEqual(len(inquiry_fields("TEST-001", "road", "x" * 240, "y" * 40)["problem"]), 240)
        for args in [("unknown", "x", ""), ("road", "x" * 241, ""), ("road", "x", "y" * 41)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                inquiry_fields("TEST-001", *args)

    def test_reject_then_handoff_then_complete(self):
        self.create()
        before = self.path.read_bytes()
        rejected = self.run_app("4", "1", "Completed", "5")
        self.assertIn("Cannot change Pending review to Completed.", rejected.stdout)
        self.assertEqual(before, self.path.read_bytes())
        accepted = self.run_app("4", "1", "Accepted", "5")
        self.assertIn("Hand this summary to the repair team", accepted.stdout)
        self.assertIn("| Accepted", self.run_app("2", "5").stdout)
        self.run_app("4", "1", "Completed", "5")
        self.assertIn("| Completed", self.run_app("3", "1", "5").stdout)
        self.assertIn("Cannot change Completed to Accepted", self.run_app("4", "1", "Accepted", "5").stdout)

    def test_declined_is_terminal_and_missing_id_is_harmless(self):
        self.create()
        self.run_app("4", "1", "Declined", "5")
        before = self.path.read_bytes()
        result = self.run_app("4", "1", "Accepted", "3", "99", "5")
        self.assertIn("Cannot change Declined to Accepted", result.stdout)
        self.assertIn("No inquiry found with that ID", result.stdout)
        self.assertEqual(before, self.path.read_bytes())

    def test_bad_file_is_preserved(self):
        self.path.write_text("{broken", encoding="utf-8")
        result = self.run_app()
        self.assertEqual(result.returncode, 1)
        self.assertIn("No data was changed", result.stdout)
        self.assertEqual(self.path.read_text(), "{broken")

    def test_failed_replace_preserves_old_data(self):
        self.create()
        before = self.path.read_bytes()
        with patch.object(Path, "replace", side_effect=OSError("test failure")):
            with self.assertRaises(OSError):
                save(self.path, json.loads(before))
        self.assertEqual(before, self.path.read_bytes())
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])


if __name__ == "__main__":
    unittest.main()
