import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from freeze_block import freeze_block

HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"


def row(variant: str, consequence: str, frequency: str, clinvar: str) -> str:
    return f"{variant},{consequence},{frequency},{clinvar},gnomAD v4 + ClinVar 2024-10,pending_review\n"


class FreezeBlockTests(unittest.TestCase):
    def test_rule_exercise_counts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(
                HEADER
                + row("v1", "missense", "0.001 in gnomAD v4", "VCV0001 in ClinVar 2024-10")
                + row("v2", "not in source records", "no population frequency in the release used", "no match in ClinVar 2024-10"),
                encoding="utf-8",
            )
            block = freeze_block(path)
            self.assertIn("- variants: 2", block)
            self.assertIn("- pending_review: 2", block)
            self.assertIn("- with_population_frequency: 1", block)
            self.assertIn("- without_population_frequency: 1", block)
            self.assertIn("- with_clinvar_match: 1", block)
            self.assertIn("- without_clinvar_match: 1", block)
            self.assertIn("- with_consequence: 1", block)
            self.assertIn("- without_consequence: 1", block)
            self.assertIn("- checker: PASS", block)


if __name__ == "__main__":
    unittest.main()
