#!/usr/bin/env python3
"""Apply human review decisions to a validated audit table (REVIEW_GATE.md).

Reads a decisions TSV (variant, decision, reason), validates it
fully, and only then writes the updated audit CSV: approved or
rejected with the reason stored in source_versions-independent
review_status. Unknown variants or missing reasons refuse the
whole run and nothing is written. The input must first pass
check_audit_table.py.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_audit_table import REQUIRED, check as _check_audit_table

from check_decisions import load_decisions


def apply_review(audit_path: Path, decisions_path: Path, output_path: Path) -> list[str]:
    problems = _check_audit_table(audit_path)
    if problems:
        return problems
    with audit_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    known = {(row.get("variant") or "").strip() for row in rows}
    decisions, problems = load_decisions(decisions_path, known)
    if problems:
        return problems
    for row in rows:
        variant = (row.get("variant") or "").strip()
        if variant in decisions:
            row["review_status"] = decisions[variant]
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUIRED)
        writer.writeheader()
        writer.writerows(rows)
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply review decisions (TSV) to a validated audit CSV.")
    parser.add_argument("audit_csv", help="Validated audit table CSV")
    parser.add_argument("decisions_tsv", help="Decisions TSV: variant, decision, reason")
    parser.add_argument("output_csv", help="Where to write the updated audit CSV")
    args = parser.parse_args()

    problems = apply_review(Path(args.audit_csv), Path(args.decisions_tsv), Path(args.output_csv))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: review decisions applied.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
