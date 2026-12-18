# Dataset candidates — public variant evidence sources

Status: source shortlist for the first evidence packages. No variant
set has been chosen yet and nothing has been downloaded. The choice
below is presented for the project owner's decision.

## Sources verified

- gnomAD downloads page (gnomad.broadinstitute.org/downloads):
  population frequency data are offered for download through Google
  Cloud Public Datasets and the AWS Registry of Open Data, and the
  page lists ClinVar GRCh38/GRCh37 browser Hail tables. Exact files
  and versions are recorded here at the selection step, before use.
- ClinVar overlap comes from the same listed ClinVar resources;
  consequence annotation follows the variant set's own records.

## Decision proposed

Freeze one small public variant set first, then record for it the
exact gnomAD release and ClinVar table versions used, with the rule
for "population frequency when it exists" written per variant before
any package is built. The exact set is fixed after the owner decides
on this proposal.

## How this was verified

- gnomAD downloads page contents (public dataset routes and ClinVar
  table listings), checked 2026-12-16. File names, versions and
  sizes are confirmed at the download step; they are not guessed
  here.
