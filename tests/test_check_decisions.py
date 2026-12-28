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


if __name__ == "__main__":
    unittest.main()
