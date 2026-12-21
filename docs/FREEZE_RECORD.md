# Freeze record template — what gets written before any package is built

Status: template fixed before any variant set is frozen. The
completed record lives in DATASET_SELECTION.md at the selection
step and is the version reference every audit row prints
(OUTPUT_FORMAT.md `source_versions`).

## Fields

| Field | Content |
| --- | --- |
| `frozen_on` | Date of the freeze |
| `variant_set` | Exact set identifier and source (name + version of the source records) |
| `variant_count` | Number of variants in the frozen set |
| `genome_build` | Build the set and evidence sources refer to |
| `gnomad_release` | Exact gnomAD release used for frequencies |
| `clinvar_version` | Exact ClinVar table/version used for overlap |
| `rule_exercise_counts` | How many rows are expected to exercise each rule outcome: with/without consequence in source, with/without population frequency, with/without ClinVar match (VARIANT_SET_PROPOSAL.md) |
| `changes` | Empty at freeze; any later change is a new record version with its reason, never an edit in place |

## Rules

- No package is built against unfrozen sources; a row built
  before its versions are recorded here does not exist.
- The counts above are expectations at freeze time; the built
  table reports the realised counts next to them, and a mismatch
  is explained in the summary, not harmonised away.
