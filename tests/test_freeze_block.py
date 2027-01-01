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


class FreezeRuleCountTests(unittest.TestCase):
    HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"

    def test_rule_outcome_counts_follow_the_prefixes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(
                self.HEADER
                + "v1,missense,0.001 in gnomAD v4,no match in ClinVar 2024-10,src v1,pending_review\n"
                + "v2,not in source records,No population frequency in gnomAD v4,likely benign in ClinVar 2024-10,src v1,approved\n"
                + "v3,synonymous,absent from gnomAD v4,no match in ClinVar 2024-10,src v1,rejected\n",
                encoding="utf-8",
            )
            self.assertEqual(
                freeze_block(path),
                "## Freeze record (from validated audit table)\n"
                "\n"
                "- variants: 3\n"
                "- pending_review: 1\n"
                "- approved: 1\n"
                "- rejected: 1\n"
                "- with_population_frequency: 2\n"
                "- without_population_frequency: 1\n"
                "- with_clinvar_match: 1\n"
                "- without_clinvar_match: 2\n"
                "- with_consequence: 2\n"
                "- without_consequence: 1\n"
                "- checker: PASS\n",
            )


class FreezeBlockCliInvalidTests(unittest.TestCase):
    def test_cli_bare_zero_frequency_fails(self) -> None:
        import subprocess

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(
                "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"
                "v1,missense,0,no match,src v1,pending_review\n",
                encoding="utf-8",
            )
            script = Path(__file__).resolve().parents[1] / "scripts" / "freeze_block.py"
            result = subprocess.run(
                [sys.executable, str(script), str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stdout.startswith("FAIL:"))
            self.assertIn("bare/empty", result.stdout)


class FreezeBlockRuleCountsTests(unittest.TestCase):
    def test_all_absent_outcomes_count_as_without(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(
                "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"
                "v1,not in source records,no population frequency,no match,src v1,pending_review\n",
                encoding="utf-8",
            )
            self.assertEqual(
                freeze_block(path),
                "## Freeze record (from validated audit table)\n"
                "\n"
                "- variants: 1\n"
                "- pending_review: 1\n"
                "- approved: 0\n"
                "- rejected: 0\n"
                "- with_population_frequency: 0\n"
                "- without_population_frequency: 1\n"
                "- with_clinvar_match: 0\n"
                "- without_clinvar_match: 1\n"
                "- with_consequence: 0\n"
                "- without_consequence: 1\n"
                "- checker: PASS\n",
            )


if __name__ == "__main__":
    unittest.main()
