#!/usr/bin/env python3
"""Count audit rows by review status (REVIEW_GATE.md progress).

Reads the CSV checked by check_audit_table.py and prints the
count for every gate status, including zeroes, so progress
through the human gate is visible without opening the table.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

STATUSES = ["pending_review", "approved", "rejected"]


def summarize(path: Path) -> dict[str, int]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    counts = Counter((row.get("review_status") or "").strip() for row in rows)
    return {status: counts.get(status, 0) for status in STATUSES} | {"total": len(rows)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Count audit rows by review status.")
    parser.add_argument("csv_path", help="Validated audit CSV")
    args = parser.parse_args()

    for status, count in summarize(Path(args.csv_path)).items():
        print(f"{status}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
