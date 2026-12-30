import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_summary_files import check as check_summaries
from render_all_summaries import render_all

HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"


def row(variant: str, status: str) -> str:
    return (
        f"{variant},missense,0.001 in gnomAD v4,no match in ClinVar 2024-10,"
        f"gnomAD v4 GRCh38 + ClinVar 2024-10,{status}\n"
    )


def write_audit(directory: str) -> Path:
    path = Path(directory) / "audit.csv"
    path.write_text(HEADER + row("v1", "pending_review") + row("v2", "approved"), encoding="utf-8")
    return path


class RenderAllSummariesTests(unittest.TestCase):
    def test_renders_all_and_output_passes_checker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = write_audit(tmp)
            out_dir = Path(tmp) / "summaries"

            variants = render_all(audit, out_dir)

            self.assertEqual(variants, ["v1", "v2"])
            self.assertEqual(check_summaries(audit, out_dir), [])

    def test_refuses_to_overwrite_existing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = write_audit(tmp)
            out_dir = Path(tmp) / "summaries"
            render_all(audit, out_dir)

            with self.assertRaises(ValueError):
                render_all(audit, out_dir)


class RenderAllEmptyAndCliTests(unittest.TestCase):
    def test_header_only_audit_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = Path(tmp) / "audit.csv"
            audit.write_text(HEADER, encoding="utf-8")
            with self.assertRaises(ValueError):
                render_all(audit, Path(tmp) / "summaries")

    def _run_cli(self, audit: Path, out_dir: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "render_all_summaries.py"),
                str(audit),
                str(out_dir),
            ],
            capture_output=True,
            text=True,
        )

    def test_cli_success_reports_count(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = write_audit(tmp)
            out_dir = Path(tmp) / "summaries"
            result = self._run_cli(audit, out_dir)
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertEqual(result.stdout.strip(), "OK: rendered 2 summaries.")
            self.assertTrue((out_dir / "v1.md").is_file())

    def test_cli_second_run_refuses_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = write_audit(tmp)
            out_dir = Path(tmp) / "summaries"
            first = self._run_cli(audit, out_dir)
            self.assertEqual(first.returncode, 0, msg=first.stderr)
            second = self._run_cli(audit, out_dir)
            self.assertEqual(second.returncode, 1)
            self.assertTrue(second.stdout.startswith("FAIL:"))



class RenderAllRefusalTests(unittest.TestCase):
    HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"
    ROW1 = (
        "chr1:1:A:G,missense,0.001 in gnomAD v4,no match in ClinVar 2024-10,"
        "gnomAD v4 GRCh38 + ClinVar 2024-10,pending_review\n"
    )
    ROW2 = (
        "chr1:2:C:T,missense,0.002 in gnomAD v4,no match in ClinVar 2024-10,"
        "gnomAD v4 GRCh38 + ClinVar 2024-10,pending_review\n"
    )

    def _write_audit(self, directory: str, body: str) -> Path:
        path = Path(directory) / "audit.csv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_one_existing_summary_refuses_everything(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = self._write_audit(tmp, self.ROW1 + self.ROW2)
            out_dir = Path(tmp) / "summaries"
            out_dir.mkdir()
            (out_dir / "chr1_1_A_G.md").write_text("old generation", encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                render_all(audit, out_dir)
            self.assertIn("refusing to overwrite existing summaries", str(ctx.exception))
            self.assertFalse((out_dir / "chr1_2_C_T.md").exists())

    def test_duplicate_variant_refuses_and_creates_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = self._write_audit(tmp, self.ROW1 + self.ROW1)
            out_dir = Path(tmp) / "summaries"
            with self.assertRaises(ValueError) as ctx:
                render_all(audit, out_dir)
            self.assertIn("appears 2 times", str(ctx.exception))
            self.assertFalse(out_dir.exists())


if __name__ == "__main__":
    unittest.main()
