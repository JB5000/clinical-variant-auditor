import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_summary_files import check, summary_filename
from render_summary import render_summary

HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"
ROW = (
    "v1,missense,0.001 in gnomAD v4,no match in ClinVar 2024-10,"
    "gnomAD v4 GRCh38 + ClinVar 2024-10,pending_review\n"
)


def setup_audit(directory: str) -> Path:
    path = Path(directory) / "audit.csv"
    path.write_text(HEADER + ROW, encoding="utf-8")
    return path


class CheckSummaryFilesTests(unittest.TestCase):
    def test_filename_sanitizes_variant(self) -> None:
        self.assertEqual(summary_filename("chr1:123/A>G"), "chr1_123_A>G.md")

    def test_rendered_summary_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = setup_audit(tmp)
            summaries = Path(tmp) / "summaries"
            summaries.mkdir()
            (summaries / "v1.md").write_text(render_summary(audit, "v1"), encoding="utf-8")
            self.assertEqual(check(audit, summaries), [])

    def test_missing_and_tampered_summary_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audit = setup_audit(tmp)
            summaries = Path(tmp) / "summaries"
            summaries.mkdir()

            self.assertTrue(any("summary file missing" in p for p in check(audit, summaries)))

            (summaries / "v1.md").write_text(
                render_summary(audit, "v1").replace("pending_review", "approved"),
                encoding="utf-8",
            )
            problems = check(audit, summaries)
            self.assertTrue(any("does not match audit status" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
