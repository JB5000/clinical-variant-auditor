import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_audit import summarize

HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"


def row(variant: str, status: str) -> str:
    return f"{variant},missense,0.001 in gnomAD v4,no match in ClinVar 2024-10,gnomAD v4 + ClinVar 2024-10,{status}\n"


class SummarizeAuditTests(unittest.TestCase):
    def test_counts_by_status_including_zeroes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(
                HEADER + row("v1", "pending_review") + row("v2", "pending_review") + row("v3", "approved"),
                encoding="utf-8",
            )
            self.assertEqual(
                summarize(path),
                {"pending_review": 2, "approved": 1, "rejected": 0, "total": 3},
            )


class SummarizeAuditCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(HEADER + body, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_audit.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_all_statuses_including_zero(self) -> None:
        result = self._run_cli(row("v1", "pending_review") + row("v2", "approved"))
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["pending_review: 1", "approved: 1", "rejected: 0", "total: 2"],
        )

    def test_cli_invalid_table_fails(self) -> None:
        result = self._run_cli(row("v1", "unknown_status"))
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class PaddedStatusCountingTests(unittest.TestCase):
    HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"

    def test_padded_status_counts_under_the_clean_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(
                self.HEADER
                + "v1,missense,0.001 in gnomAD v4,no match,src v1, approved \n"
                + "v2,missense,0.001 in gnomAD v4,no match,src v1,pending_review\n",
                encoding="utf-8",
            )
            self.assertEqual(
                summarize(path),
                {"pending_review": 1, "approved": 1, "rejected": 0, "total": 2},
            )


if __name__ == "__main__":
    unittest.main()
