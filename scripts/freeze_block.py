#!/usr/bin/env python3
"""Emit the draft freeze-record block from a validated audit table.

Counts follow FREEZE_RECORD.md: rows, counts by review status,
and how many rows exercise each rule outcome (frequency present
vs stated absent, ClinVar match vs no match, consequence present
vs not in source records). Refuses invalid tables.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_audit_table import check as _check_audit_table
from summarize_audit import summarize as _summarize_audit

NO_FREQUENCY_PREFIX = "no population frequency"
NO_MATCH_PREFIX = "no match"
NO_CONSEQUENCE = "not in source records"


def freeze_block(path: Path) -> str:
    problems = _check_audit_table(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    statuses = _summarize_audit(path)
    with_frequency = sum(
        1 for r in rows if not (r.get("population_frequency") or "").strip().lower().startswith(NO_FREQUENCY_PREFIX)
    )
    clinvar_match = sum(
        1 for r in rows if not (r.get("clinvar_overlap") or "").strip().lower().startswith(NO_MATCH_PREFIX)
    )
    with_consequence = sum(1 for r in rows if (r.get("consequence") or "").strip() != NO_CONSEQUENCE)
    total = len(rows)
    lines = ["## Freeze record (from validated audit table)", ""]
    lines.append(f"- variants: {total}")
    for status in ("pending_review", "approved", "rejected"):
        lines.append(f"- {status}: {statuses[status]}")
    lines.append(f"- with_population_frequency: {with_frequency}")
    lines.append(f"- without_population_frequency: {total - with_frequency}")
    lines.append(f"- with_clinvar_match: {clinvar_match}")
    lines.append(f"- without_clinvar_match: {total - clinvar_match}")
    lines.append(f"- with_consequence: {with_consequence}")
    lines.append(f"- without_consequence: {total - with_consequence}")
    lines.append("- checker: PASS")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print the clinical freeze-record block from an audit CSV.")
    parser.add_argument("csv_path", help="Audit CSV (validated first)")
    args = parser.parse_args()

    try:
        print(freeze_block(Path(args.csv_path)))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
