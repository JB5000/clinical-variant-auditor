# Evidence rules (draft for review)

Status: draft rules for the first evidence packages. No variant set
has been frozen yet; exact source versions are recorded in
DATASET_SELECTION.md at the selection step, before any package is
built. These rules say what may be claimed, and what must be printed
next to every claim.

## Rules per claim

1. **Consequence** — quoted from the chosen variant set's own
   records, with the source named on the row. If the source records
   carry no consequence for a variant, the field says so; a
   consequence is never inferred silently.
2. **Population frequency** — quoted only when the variant is present
   in the chosen gnomAD release for the matching genome build. When
   it is absent, the row says "no population frequency in the
   release used" — absence is never printed as zero.
3. **ClinVar overlap** — marked present only when the variant matches
   a record in the chosen ClinVar table version; the matched record
   and version are printed on the row.
4. **Rule next to every claim** — each row of the audit table carries
   its rule, source and version beside the claim, so a reviewer can
   re-check line by line without opening the code.
5. **Human gate** — every package stops at human review. The output
   language never presents itself as a diagnosis and never suggests
   treatment.

## Non-goals

No silent inference, no frequency printed as zero when absent, and
no claim without its rule and version attached.
