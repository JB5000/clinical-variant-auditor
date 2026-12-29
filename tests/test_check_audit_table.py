import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_audit_table import check

HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"
GOOD_ROW = (
    "chr1:12345:A:G,missense,0.0012 in gnomAD v4,no match in ClinVar 2024-10,"
    "gnomAD v4 GRCh38 + ClinVar 2024-10,pending_review\n"
)


def write(directory: str, body: str, header: str = HEADER) -> Path:
    path = Path(directory) / "audit.csv"
    path.write_text(header + body, encoding="utf-8")
    return path


class CheckAuditTableTests(unittest.TestCase):
    def test_valid_row_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(check(write(tmp, GOOD_ROW)), [])

    def test_header_must_match_exactly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, GOOD_ROW, header="variant,consequence\n")
            self.assertTrue(any("header must be exactly" in p for p in check(path)))

    def test_bare_zero_frequency_and_bad_status_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = GOOD_ROW.replace("0.0012 in gnomAD v4", "0").replace("pending_review", "done")
            problems = check(write(tmp, bad))
            self.assertTrue(any("bare/empty" in p for p in problems))
            self.assertTrue(any("review_status" in p for p in problems))


class CheckAuditTableCliTests(unittest.TestCase):
    def _run_cli(self, body: str, header: str = HEADER) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body, header=header)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_audit_table.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli(GOOD_ROW)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: audit table satisfies the format and gate vocabulary.")

    def test_cli_wrong_header_fails(self) -> None:
        result = self._run_cli(GOOD_ROW, header="variant,consequence\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("header must be exactly", result.stdout)



if __name__ == "__main__":
    unittest.main()
