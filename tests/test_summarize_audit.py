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


if __name__ == "__main__":
    unittest.main()
