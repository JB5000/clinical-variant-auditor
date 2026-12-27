#!/usr/bin/env python3
"""Render one summary file per audit row into a directory.

Uses render_summary.py per variant (which validates the audit
table first) and the <variant>.md naming convention checked by
check_summary_files.py. Refuses to overwrite existing files, so
a re-run can never silently mix two generations of summaries.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_summary_files import summary_filename
from render_summary import render_summary


def render_all(audit_path: Path, output_dir: Path) -> list[str]:
    # render_summary validates the table on the first row already;
    # load variants here to know what to render.
    with audit_path.open(newline="", encoding="utf-8") as handle:
        variants = [(row.get("variant") or "").strip() for row in csv.DictReader(handle)]
    if not variants:
        raise ValueError("audit table has no data rows")
    texts = {variant: render_summary(audit_path, variant) for variant in variants}
    existing = [summary_filename(v) for v in variants if (output_dir / summary_filename(v)).exists()]
    if existing:
        raise ValueError(f"refusing to overwrite existing summaries: {existing}")
    output_dir.mkdir(parents=True, exist_ok=True)
    for variant, text in texts.items():
        (output_dir / summary_filename(variant)).write_text(text, encoding="utf-8")
    return variants


def main() -> int:
    parser = argparse.ArgumentParser(description="Render all variant summaries into a directory.")
    parser.add_argument("audit_csv", help="Validated audit CSV")
    parser.add_argument("output_dir", help="Directory for <variant>.md files")
    args = parser.parse_args()

    try:
        variants = render_all(Path(args.audit_csv), Path(args.output_dir))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    print(f"OK: rendered {len(variants)} summaries.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
