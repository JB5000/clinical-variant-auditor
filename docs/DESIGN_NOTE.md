# Design note (one page)

## Input

A small public variant set (chosen and recorded in
DATASET_CANDIDATES.md) plus public evidence sources for consequence,
population frequency and ClinVar overlap.

## Processing

- For each variant, assemble one evidence package: consequence,
  population frequency when it exists, and ClinVar overlap.
- Emit a transparent table where the rule behind every claim is
  printed next to the claim.
- Stop at a human review gate: packages are presented for review,
  never as a diagnosis.

## Output

- Evidence packages and the audit table from a single command, with
  tests, in plain language.

## Non-goals for the first version

- No diagnosis, no treatment suggestion, and no large cohort work:
  one small set, fully auditable line by line.
