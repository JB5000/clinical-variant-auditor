import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_audit import summarize

HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"


class SummarizeGuardTests(unittest.TestCase):
    def test_bare_zero_frequency_raises_instead_of_counting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(
                HEADER
                + "v1,missense,0,no match in ClinVar 2024-10,gnomAD v4 + ClinVar 2024-10,pending_review\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()
