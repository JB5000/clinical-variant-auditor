# Clinical Variant Auditor

**Status: design stage.** No variant set has been chosen yet and no
evidence package has been built in this repository yet. This file
records the question and the selection criteria the first version will
follow, and it will be replaced by the full plain-language README
(question, data, command, results, limitations) once the first
evidence packages run end to end.

Design documents prepared so far: `docs/DESIGN_NOTE.md`,
`docs/DATASET_CANDIDATES.md`, `docs/DATASET_SELECTION.md`,
`docs/EVIDENCE_RULES.md`, `docs/OUTPUT_FORMAT.md`,
`docs/VARIANT_SET_PROPOSAL.md`, `docs/FREEZE_RECORD.md`,
`docs/REVIEW_GATE.md` and `docs/SUMMARY_TEMPLATE.md`, plus the
tested input checkers in `scripts/` (`check_audit_table.py`,
`summarize_audit.py`). No variant set has been frozen and no
evidence package has been built yet.

Scripts prepared so far (all tested, none run on real variant data yet):
`scripts/check_audit_table.py`, `scripts/summarize_audit.py`,
`scripts/apply_review.py`, `scripts/render_summary.py`,
`scripts/render_all_summaries.py`, `scripts/check_summary_files.py`
and `scripts/freeze_block.py`.

## Question

For a small public set of variants, can each variant be presented as
a transparent evidence package — consequence, population frequency
when it exists, and ClinVar overlap — with the rule written next to
every claim and a human review gate before anything leaves the tool?

## How the variant set will be chosen

- A small public variant set with stable public references
  (accessions or DOIs) that can be cited.
- Public evidence sources for consequence, population frequency and
  ClinVar overlap, each recorded with its exact source and version
  before use.
- The chosen set, with its source references, documented in this
  repository before pipeline code is built around it.

## Planned approach

- One command from variant list to evidence packages and a
  transparent table, with tests before anything is presented.
- The rule behind every claim printed next to the claim.
- A human review gate in the flow. This tool presents evidence for
  review; it never presents a diagnosis.

## Limitations

- No variant set has been selected and no evidence package has been
  built yet. Nothing in this repository is a result, and nothing here
  is medical advice or a diagnosis.
