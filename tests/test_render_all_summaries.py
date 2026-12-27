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


if __name__ == "__main__":
    unittest.main()
