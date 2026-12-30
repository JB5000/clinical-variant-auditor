#!/usr/bin/env python3
"""Validate an audit table against OUTPUT_FORMAT.md before review.

The header must be exactly the six format columns. Row checks:
variant present, review_status in the gate vocabulary, and no
bare-zero population frequency (absence must be stated in words,
per EVIDENCE_RULES.md rule 2). Exit 1 prints every problem found.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = [
    "variant",
    "consequence",
    "population_frequency",
    "clinvar_overlap",
    "source_versions",
    "review_status",
]
STATUSES = {"pending_review", "approved", "rejected"}
def _is_bare_zero(value: str) -> bool:
    if not value:
        return True
    try:
        return float(value) == 0.0
    except ValueError:
        return False


def check(path: Path) -> list[str]:
    if not path.is_file():
        return [f"input file not found: {path}"]
    problems: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames or []
        if header != REQUIRED:
            return [f"header must be exactly {REQUIRED}, got {header}"]
        rows = list(reader)
    if not rows:
        return ["audit table has no data rows"]
    for number, row in enumerate(rows, start=2):
        if not (row.get("variant") or "").strip():
            problems.append(f"row {number}: empty variant")
        status = (row.get("review_status") or "").strip()
        if status not in STATUSES:
            problems.append(f"row {number}: review_status {status!r} not in {sorted(STATUSES)}")
        frequency = (row.get("population_frequency") or "").strip()
        if _is_bare_zero(frequency):
            problems.append(
                f"row {number}: population_frequency is bare/empty ({frequency!r}); "
                "absence must be stated in words, never as zero"
            )
        if not (row.get("source_versions") or "").strip():
            problems.append(f"row {number}: empty source_versions")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a clinical audit table CSV.")
    parser.add_argument("csv_path", help="Audit CSV with the six OUTPUT_FORMAT.md columns")
    args = parser.parse_args()

    problems = check(Path(args.csv_path))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: audit table satisfies the format and gate vocabulary.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
