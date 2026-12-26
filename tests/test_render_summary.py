import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from render_summary import render_summary

HEADER = "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"
ROW = (
    "v1,missense,0.001 in gnomAD v4,no match in ClinVar 2024-10,"
    "gnomAD v4 GRCh38 + ClinVar 2024-10,pending_review\n"
)


def write(directory: str, body: str = ROW) -> Path:
    path = Path(directory) / "audit.csv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class RenderSummaryTests(unittest.TestCase):
    def test_renders_row_with_status_verbatim(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            text = render_summary(write(tmp), "v1")
            self.assertIn("**Variant:** `v1`", text)
            self.assertIn("- Consequence: missense", text)
            self.assertIn("- pending_review", text)

    def test_unknown_variant_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                render_summary(write(tmp), "vX")

    def test_duplicate_variant_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                render_summary(write(tmp, ROW + ROW), "v1")


if __name__ == "__main__":
    unittest.main()
