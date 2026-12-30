import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from apply_review import apply_review
from check_audit_table import check as check_audit

HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"


def audit_row(variant: str) -> str:
    return (
        f"{variant},missense,0.001 in gnomAD v4,no match in ClinVar 2024-10,"
        "gnomAD v4 GRCh38 + ClinVar 2024-10,pending_review\n"
    )


def write_audit(directory: str) -> Path:
    path = Path(directory) / "audit.csv"
    path.write_text(HEADER + audit_row("v1") + audit_row("v2"), encoding="utf-8")
    return path


class ApplyReviewTests(unittest.TestCase):
    def test_decisions_applied_and_output_validates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = write_audit(tmp)
            decisions = Path(tmp) / "decisions.tsv"
            decisions.write_text(
                "variant\tdecision\treason\nv1\tapproved\trule and versions verified\n",
                encoding="utf-8",
            )
            output = Path(tmp) / "reviewed.csv"

            self.assertEqual(apply_review(audit, decisions, output), [])
            self.assertEqual(check_audit(output), [])
            with output.open(newline="", encoding="utf-8") as handle:
                rows = {r["variant"]: r["review_status"] for r in csv.DictReader(handle)}
            self.assertEqual(rows, {"v1": "approved", "v2": "pending_review"})

    def test_unknown_variant_refuses_and_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = write_audit(tmp)
            decisions = Path(tmp) / "decisions.tsv"
            decisions.write_text(
                "variant\tdecision\treason\nvX\tapproved\tlooked fine\n",
                encoding="utf-8",
            )
            output = Path(tmp) / "reviewed.csv"

            problems = apply_review(audit, decisions, output)

            self.assertTrue(any("unknown variant" in p for p in problems))
            self.assertFalse(output.exists())

    def test_missing_reason_refuses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = write_audit(tmp)
            decisions = Path(tmp) / "decisions.tsv"
            decisions.write_text("variant\tdecision\treason\nv1\trejected\t\n", encoding="utf-8")
            output = Path(tmp) / "reviewed.csv"

            problems = apply_review(audit, decisions, output)

            self.assertTrue(any("empty reason" in p for p in problems))
            self.assertFalse(output.exists())


class ApplyReviewCliTests(unittest.TestCase):
    def _run_cli(self, decisions_text: str, tmp: str) -> subprocess.CompletedProcess:
        audit = write_audit(tmp)
        decisions = Path(tmp) / "decisions.tsv"
        decisions.write_text(decisions_text, encoding="utf-8")
        output = Path(tmp) / "reviewed.csv"
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "apply_review.py"),
                str(audit),
                str(decisions),
                str(output),
            ],
            capture_output=True, text=True,
        )
        return result

    def test_cli_success_applies_decisions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self._run_cli(
                "variant\tdecision\treason\nv1\tapproved\trule and versions verified\n", tmp
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertEqual(result.stdout.strip(), "OK: review decisions applied.")
            with (Path(tmp) / "reviewed.csv").open(newline="", encoding="utf-8") as handle:
                rows = {r["variant"]: r["review_status"] for r in csv.DictReader(handle)}
            self.assertEqual(rows["v1"], "approved")

    def test_cli_unknown_variant_fails_and_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self._run_cli("variant\tdecision\treason\nvX\tapproved\tok\n", tmp)
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stdout.startswith("FAIL:"))
            self.assertFalse((Path(tmp) / "reviewed.csv").exists())



class ApplyReviewGuardTests(unittest.TestCase):
    def test_header_only_decisions_write_unchanged_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = write_audit(tmp)
            decisions = Path(tmp) / "decisions.tsv"
            decisions.write_text("variant\tdecision\treason\n", encoding="utf-8")
            output = Path(tmp) / "reviewed.csv"

            self.assertEqual(apply_review(audit, decisions, output), [])
            self.assertTrue(output.is_file())
            self.assertEqual(check_audit(output), [])
            with output.open(newline="", encoding="utf-8") as handle:
                rows = {r["variant"]: r["review_status"] for r in csv.DictReader(handle)}
            self.assertEqual(rows, {"v1": "pending_review", "v2": "pending_review"})

    def test_invalid_audit_refuses_and_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = Path(tmp) / "audit.csv"
            audit.write_text(
                HEADER + audit_row("v1").replace("0.001 in gnomAD v4", "0"),
                encoding="utf-8",
            )
            decisions = Path(tmp) / "decisions.tsv"
            decisions.write_text("variant\tdecision\treason\n", encoding="utf-8")
            output = Path(tmp) / "reviewed.csv"

            problems = apply_review(audit, decisions, output)
            self.assertTrue(any("bare/empty" in p for p in problems))
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
