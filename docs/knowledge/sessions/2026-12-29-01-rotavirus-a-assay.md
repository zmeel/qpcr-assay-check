---
type: Session
title: "Session 2026-12-29: rotavirus A assay file"
description: The laboratory's rotavirus A NSP3 RT-PCR (LUMC assay, NED probe) made into an assay file, with two NCBI references, one per forward primer; a QC-only run, no full run yet.
tags: [session, assay]
status: draft
generated: { by: claude-code/agent, at: 2026-12-29T12:00:00Z }
sources:
  - id: assay
    resource: ../assays/rotavirus-a-nsp3.md
    title: Rotavirus A, NSP3 (LUMC assay, NED)
---

# What happened

- **Request:** the user sent a screenshot of the laboratory's oligo table and asked whether it
  was enough for an assay file. Three questions answered by the user: the highlighted T is an
  ordinary T; "NED replacement" is NED; annealing 60 C.
- **Built:** `docs/examples/rotavirus_a_nsp3.yaml` ([assay](../assays/rotavirus-a-nsp3.md)).
  - **Taxonomy and records:** taxids, the near-neighbour species, the clinical organism names
    and the record count were looked up live at NCBI.
  - **References:** two, from NCBI records, because the two forward primers serve two
    lineages.
- **QC-only run:** four design review points, no limit crossed.
- **First run** (20261229T123055Z, NAS on code 0e222cc, not yet rebuilt):
  - **Near neighbours "Exceeds limit":** 29 rotavirus C amplicons, all on rotavirus A records
    that NCBI files under rotavirus C as "Porcine rotavirus" (10913).
  - **Fix:** the user chose "Build code exclusion". New assay field `off_target_exclude`; the
    rotavirus file leaves 10913 out. Checked with live NCBI lineages: rotavirus C is searched
    NOT txid10913.
- **Then all three proposals** (the user: "Apply all three"):
  - status by release year in the rotavirus file;
  - `max_sites_per_query` 6,000 and at most 4 taxa per search; `hitlist_size` stays, its
    maximum being unverified;
  - the species figure and sheet only when at least 90% of the genomes carry a binomial
    name.

- **Second run** (20261229T130837Z, NAS on d2f9414, so without the three settings):
  - the exclusion worked: near neighbours no amplicon, 7 relevant hits;
  - Part A's new layout: sign-off on 2 pages.
  - **Gap found:** the reason for the exclusion reached only the command line. The report's
    Searches table now shows what each tier was searched without, and every entry with its
    reason.

# Related

- [Assay page](../assays/rotavirus-a-nsp3.md)
