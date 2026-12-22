#!/usr/bin/env python3
"""Count audit rows by review status (REVIEW_GATE.md progress).

Refuses invalid input: check_audit_table.py runs first and any
problem raises ValueError before counting. Prints the count for
every gate status, including zeroes.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_audit_table import check as _check_audit_table

STATUSES = ["pending_review", "approved", "rejected"]


def summarize(path: Path) -> dict[str, int]:
    problems = _check_audit_table(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    counts = Counter((row.get("review_status") or "").strip() for row in rows)
    return {status: counts.get(status, 0) for status in STATUSES} | {"total": len(rows)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Count audit rows by review status (validated first).")
    parser.add_argument("csv_path", help="Audit CSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.csv_path))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    for status, count in summary.items():
        print(f"{status}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
