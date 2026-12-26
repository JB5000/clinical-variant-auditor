#!/usr/bin/env python3
"""Render one variant's plain-language evidence summary (SUMMARY_TEMPLATE.md).

Refuses invalid input: check_audit_table.py runs first. The
variant must match exactly one audit row. Wording for absences
comes from the row itself (fixed phrases from the gate rules),
and the review status is printed verbatim — a pending row is
labelled pending, never presented as reviewed.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_audit_table import check as _check_audit_table


def render_summary(path: Path, variant: str) -> str:
    problems = _check_audit_table(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if (r.get("variant") or "").strip() == variant]
    if not rows:
        raise ValueError(f"variant {variant!r} not found in audit table")
    if len(rows) > 1:
        raise ValueError(f"variant {variant!r} appears {len(rows)} times in audit table")
    row = rows[0]
    return (
        f"**Variant:** `{variant}`\n"
        f"\n"
        f"**What the records say**\n"
        f"\n"
        f"- Consequence: {row['consequence']}\n"
        f"- Population frequency: {row['population_frequency']}\n"
        f"- ClinVar: {row['clinvar_overlap']}\n"
        f"- Source versions: {row['source_versions']}\n"
        f"\n"
        f"**Review status**\n"
        f"\n"
        f"- {row['review_status']}\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Render one variant's evidence summary from a validated audit CSV.")
    parser.add_argument("audit_csv", help="Validated audit CSV")
    parser.add_argument("variant", help="Variant identifier to render")
    args = parser.parse_args()

    try:
        print(render_summary(Path(args.audit_csv), args.variant))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
