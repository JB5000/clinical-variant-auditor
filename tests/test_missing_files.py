import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MissingFileCliTests(unittest.TestCase):
    def run_script(self, name: str, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / name), *args],
            capture_output=True,
            text=True,
            timeout=60,
        )

    def test_checkers_fail_cleanly_on_missing_input(self) -> None:
        for name, args in (
            ("check_audit_table.py", ("/nonexistent/missing.csv",)),
            ("check_summary_files.py", ("/nonexistent/missing.csv", "/nonexistent/summaries")),
            ("summarize_audit.py", ("/nonexistent/missing.csv",)),
            ("render_summary.py", ("/nonexistent/missing.csv", "v1")),
        ):
            with self.subTest(script=name):
                result = self.run_script(name, *args)
                self.assertEqual(result.returncode, 1)
                self.assertIn("input file not found", result.stdout)
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
