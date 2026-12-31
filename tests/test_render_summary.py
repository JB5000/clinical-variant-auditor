import subprocess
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


class RenderSummaryEdgeTests(unittest.TestCase):
    def test_invalid_audit_table_refused_before_render(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(
                "variant,consequence\nv1,missense\n", encoding="utf-8"
            )
            with self.assertRaises(ValueError):
                render_summary(path, "v1")


class RenderSummaryCliTests(unittest.TestCase):
    def _run_cli(self, variant: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp)
            return subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "render_summary.py"),
                    str(path),
                    variant,
                ],
                capture_output=True,
                text=True,
            )

    def test_cli_success_prints_summary(self) -> None:
        result = self._run_cli("v1")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("**Variant:** `v1`", result.stdout)

    def test_cli_unknown_variant_fails(self) -> None:
        result = self._run_cli("vX")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class RenderExactTextTests(unittest.TestCase):
    def test_rendered_text_matches_the_template_exactly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.csv"
            path.write_text(
                "variant,consequence,population_frequency,clinvar_overlap,source_versions,review_status\n"
                "v1,missense,0.001 in gnomAD v4,no match in ClinVar 2024-10,"
                "gnomAD v4 GRCh38 + ClinVar 2024-10,pending_review\n",
                encoding="utf-8",
            )
            self.assertEqual(
                render_summary(path, "v1"),
                "**Variant:** `v1`\n"
                "\n"
                "**What the records say**\n"
                "\n"
                "- Consequence: missense\n"
                "- Population frequency: 0.001 in gnomAD v4\n"
                "- ClinVar: no match in ClinVar 2024-10\n"
                "- Source versions: gnomAD v4 GRCh38 + ClinVar 2024-10\n"
                "\n"
                "**Review status**\n"
                "\n"
                "- pending_review\n",
            )


if __name__ == "__main__":
    unittest.main()
