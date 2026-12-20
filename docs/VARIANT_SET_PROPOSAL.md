# First variant set proposal — freeze criteria

Status: proposal criteria for the owner's decision. No variant set
has been frozen and nothing has been downloaded yet.

## What "small and frozen" means here

The first set is picked so every evidence rule in EVIDENCE_RULES.md
is exercised at least once, then frozen with its versions before
any package is built:

- variants whose source records carry a consequence (rule 1 has
  something to quote), plus at least one variant without one
  (rule 1 must say so in words);
- variants present in the chosen gnomAD release (rule 2 quotes a
  real frequency) and variants absent from it (rule 2 must print
  "no population frequency in the release used", never zero);
- variants matching the chosen ClinVar table version (rule 3
  prints the matched record) and variants with no match (rule 3
  prints the absence with its version).

## Freezing step

Before any download: record the exact set, the gnomAD release and
build, the ClinVar table version and the source-record version in
DATASET_SELECTION.md, with the count of variants. After freezing,
the set does not change to make the results prettier; a different
set is a new version with its own record.

## Why criteria before names

Picking named variants before the rules exist invites choosing the
ones that look cleanest. These criteria choose the set that tests
the rules, including the uncomfortable rows.
