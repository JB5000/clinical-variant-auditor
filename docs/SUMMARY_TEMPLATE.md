# Evidence package summary template (plain language)

Status: template fixed before any package is built. The example
row is a placeholder showing shape only; it cites no real variant
and no real frequencies.

## Template

**Variant:** `<identifier as recorded in the frozen set>`

**What the records say**

- Consequence: `<quoted from source records, source named>` — or
  "not in source records".
- Population frequency: `<frequency with gnomAD release and
  genome build>` — or "no population frequency in the release
  used".
- ClinVar: `<matched record and table version>` — or "no match
  in the ClinVar version used".

**What is uncertain**

- `<each missing or weak piece, in words, from the audit row>`

**Review status**

- `<pending_review / approved / rejected with one-line reason>`
  (REVIEW_GATE.md). Nothing here is a diagnosis.

## Rules

- The summary is generated from the audit table rows
  (OUTPUT_FORMAT.md); wording for absences is the fixed wording
  above, never a bare zero or a blank.
- A summary exists only for rows the gate has decided; pending
  rows are labelled pending wherever they appear.
