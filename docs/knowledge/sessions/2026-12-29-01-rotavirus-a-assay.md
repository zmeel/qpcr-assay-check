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
- **Not done:** a full run (the user's, on the NAS).

# Related

- [Assay page](../assays/rotavirus-a-nsp3.md)
