#!/usr/bin/env python3
"""Validate a review-decisions TSV on its own (REVIEW_GATE.md).

Decisions file columns: variant, decision, reason. Every
decision must name a variant present in the audit table the
caller supplies, be approved or rejected, and carry a one-line
reason. apply_review.py reuses this validation.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

DECISIONS = {"approved", "rejected"}
REQUIRED = ["variant", "decision", "reason"]


def load_decisions(path: Path, known_variants: set[str]) -> tuple[dict[str, str], list[str]]:
    problems: list[str] = []
    decisions: dict[str, str] = {}
    if not path.is_file():
        return {}, [f"input file not found: {path}"]
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            return {}, [f"decisions file missing columns: {missing}"]
        for number, row in enumerate(reader, start=2):
            variant = (row.get("variant") or "").strip()
            decision = (row.get("decision") or "").strip()
            reason = (row.get("reason") or "").strip()
            if variant not in known_variants:
                problems.append(f"row {number}: unknown variant {variant!r}")
            if decision not in DECISIONS:
                problems.append(f"row {number}: decision {decision!r} not in {sorted(DECISIONS)}")
            if not reason:
                problems.append(f"row {number}: empty reason for {variant!r}")
            if variant in decisions:
                problems.append(f"row {number}: duplicate decision for {variant!r}")
            decisions[variant] = decision
    return decisions, problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a review-decisions TSV against an audit CSV.")
    parser.add_argument("decisions_tsv", help="Decisions TSV: variant, decision, reason")
    parser.add_argument("audit_csv", help="Audit CSV whose variants are known")
    args = parser.parse_args()

    audit_path = Path(args.audit_csv)
    if not audit_path.is_file():
        print(f"FAIL: input file not found: {audit_path}")
        return 1
    with audit_path.open(newline="", encoding="utf-8") as handle:
        known = {(row.get("variant") or "").strip() for row in csv.DictReader(handle)}
    _decisions, problems = load_decisions(Path(args.decisions_tsv), known)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: decisions file satisfies the review gate rules.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
