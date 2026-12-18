# Dataset selection protocol

Status: no variant set has been chosen yet. This document fixes how
the first small public variant set and its evidence sources will be
chosen, so the choice is auditable before any code is written around
it.

## Selection criteria

The first inputs only enter when all of these hold:

- A small public variant set with stable public references
  (accessions or DOIs) that can be cited.
- Public evidence for consequence, population frequency (when a
  variant has it) and ClinVar overlap, each source recorded with its
  exact version or release before use.
- Small enough to present end to end first: a few variants, not a
  cohort.

## Record for each input chosen

For every input, record here before using it:

| Field | What to write |
| --- | --- |
| Variant set reference | Accession or DOI, with link |
| Evidence sources | Consequence, population-frequency and ClinVar sources with versions |
| Coverage notes | Which fields are present or missing per variant |
| Size | Number of variants and approximate download sizes |
| Decision | First subset, reserve, or out, with the reason |

## Next step after this protocol

Fill one record per candidate input from the actual public records,
choose the first subset, and only then build the minimal end-to-end
evidence package (one variant, full table, human gate) around it.
