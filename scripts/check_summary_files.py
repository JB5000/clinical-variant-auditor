#!/usr/bin/env python3
"""Check rendered per-variant summary files against the audit table.

Convention (this project): one Markdown file per variant in the
summaries directory, named after the variant with "/" and ":"
replaced by "_". Each file must carry the SUMMARY_TEMPLATE.md
headings, name its variant, and state the audit row's review
status verbatim. A missing or tampered summary fails here
instead of reaching a reviewer unnoticed.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

HEADINGS = ["**What the records say**", "**Review status**"]


def summary_filename(variant: str) -> str:
    return variant.replace("/", "_").replace(":", "_") + ".md"


def check(audit_path: Path, summaries_dir: Path) -> list[str]:
    if not audit_path.is_file():
        return [f"input file not found: {audit_path}"]
    problems: list[str] = []
    with audit_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        return ["audit table has no data rows"]
    for row in rows:
        variant = (row.get("variant") or "").strip()
        status = (row.get("review_status") or "").strip()
        path = summaries_dir / summary_filename(variant)
        if not path.is_file():
            problems.append(f"{variant}: summary file missing ({path.name})")
            continue
        text = path.read_text(encoding="utf-8")
        if f"**Variant:** `{variant}`" not in text:
            problems.append(f"{variant}: summary does not name the variant")
        for heading in HEADINGS:
            if heading not in text:
                problems.append(f"{variant}: summary missing heading {heading}")
        if f"- {status}" not in text:
            problems.append(f"{variant}: summary status does not match audit status {status!r}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Check rendered summary files against a validated audit CSV.")
    parser.add_argument("audit_csv", help="Audit CSV")
    parser.add_argument("summaries_dir", help="Directory of <variant>.md summary files")
    args = parser.parse_args()

    problems = check(Path(args.audit_csv), Path(args.summaries_dir))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: every audit row has a matching rendered summary.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
