import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_decisions import load_decisions

KNOWN = {"v1", "v2"}


def write(directory: str, body: str, name: str = "decisions.tsv") -> Path:
    path = Path(directory) / name
    path.write_text(body, encoding="utf-8")
    return path


class LoadDecisionsTests(unittest.TestCase):
    def test_valid_decisions_load(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "variant\tdecision\treason\nv1\tapproved\tverified\n")
            decisions, problems = load_decisions(path, KNOWN)
            self.assertEqual(problems, [])
            self.assertEqual(decisions, {"v1": "approved"})

    def test_unknown_bad_and_reasonless_decisions_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "variant\tdecision\treason\n"
                "vX\tapproved\tok\n"
                "v1\tmaybe\tok\n"
                "v2\trejected\t\n",
            )
            _decisions, problems = load_decisions(path, KNOWN)
            self.assertTrue(any("unknown variant" in p for p in problems))
            self.assertTrue(any("not in" in p for p in problems))
            self.assertTrue(any("empty reason" in p for p in problems))

    def test_missing_file_and_missing_column(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _d, problems = load_decisions(Path(tmp) / "absent.tsv", KNOWN)
            self.assertTrue(any("input file not found" in p for p in problems))

            path = write(tmp, "variant\tdecision\nv1\tapproved\n")
            _d, problems = load_decisions(path, KNOWN)
            self.assertTrue(any("missing columns" in p for p in problems))


AUDIT_HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"
AUDIT_ROW = (
    "v1,missense,0.001 in gnomAD v4,no match in ClinVar 2024-10,"
    "gnomAD v4 GRCh38 + ClinVar 2024-10,pending_review\n"
)


class CheckDecisionsCliTests(unittest.TestCase):
    def _run_cli(self, decisions_text: str, audit_text: str = AUDIT_HEADER + AUDIT_ROW) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            decisions = write(tmp, decisions_text)
            audit = write(tmp, audit_text, name="audit.csv")
            return subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "check_decisions.py"),
                    str(decisions),
                    str(audit),
                ],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("variant\tdecision\treason\nv1\tapproved\tverified\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: decisions file satisfies the review gate rules.")

    def test_cli_unknown_variant_fails(self) -> None:
        result = self._run_cli("variant\tdecision\treason\nvX\tapproved\tok\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("unknown variant", result.stdout)

    def test_cli_missing_audit_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            decisions = write(tmp, "variant\tdecision\treason\nv1\tapproved\tverified\n")
            missing = Path(tmp) / "absent.csv"
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_decisions.py"), str(decisions), str(missing)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stdout.startswith("FAIL: input file not found:"))



if __name__ == "__main__":
    unittest.main()
