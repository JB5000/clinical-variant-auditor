# Human review gate — how packages leave the tool

Status: gate design for the first evidence packages. No variant set
has been frozen yet; this page fixes who checks what before
anything is presented as reviewed.

## Flow

1. **Generated:** the single command emits the audit table
   (OUTPUT_FORMAT.md) with every row `pending_review`.
2. **Reviewed:** a human reviewer checks each row against its own
   rule: consequence source named, absence of frequency stated
   in words (never zero), ClinVar version matching the freeze
   record, source versions identical to DATASET_SELECTION.md.
3. **Decided:** each row becomes `approved` or `rejected` with a
   one-line reason stored next to it. A rejected row stays in the
   table with its reason; it is never deleted to look cleaner.
4. **Presented:** summaries are generated only from approved rows
   and keep the review wording: evidence with its rule and
   version, never a diagnosis, never a treatment suggestion.

## What the gate refuses

- Rows whose rule, source or version is missing.
- Language that presents a package as a diagnosis.
- Silent changes to the frozen variant set or versions after
  review has started; any change starts a new versioned record.
