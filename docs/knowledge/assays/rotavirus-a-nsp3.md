---
type: Assay
title: Rotavirus A, NSP3 (LUMC assay, NED)
description: The laboratory's faecal rotavirus A RT-PCR - two forward primers (two forms of a published degenerate NSP3 primer), one reverse primer and a 33-nt NED/BHQ2 probe at the 3' end of segment 7, 84 bp; supplied by the user from the laboratory's oligo table, no live run yet.
resource: ../../examples/rotavirus_a_nsp3.yaml
tags: [assay, example, RNA, virus]
status: draft
generated: { by: claude-code/agent, at: 2026-12-29T12:00:00Z }
sources:
  - id: assay-file
    resource: ../../examples/rotavirus_a_nsp3.yaml
    title: docs/examples/rotavirus_a_nsp3.yaml (provenance and checks in its header)
  - id: session
    resource: ../sessions/2026-12-29-01-rotavirus-a-assay.md
    title: "Session 2026-12-29: rotavirus A assay file"
---

# Provenance

Supplied by the user on 2026-12-29 from the laboratory's oligo table: an LUMC assay, also used
by Radboud and UMCG. The user confirmed the label (NED), that a highlighted T in the probe is an
ordinary T, and annealing at 60 C. No publication was given.[^assay-file]

# What was checked (live at NCBI, 2026-12-29)

- **Published relatives:** Frov and Frov2 are two forms of a published degenerate NSP3
  forward primer. Rrov is the published reverse primer moved 1 base. The probe extends the
  published 23-mer by 10 nt. Found by web search, not checked against the paper.
- **Two references, one per forward primer:** LC751801.1 (human G1P[8], Wa-like) for Frov2
  and QB424006.1 (human G12P[6]) for Frov. Each has the 84-bp amplicon with its primer, Rrov
  and the probe exact.
- **The two forward primers cover two lineages:** of the 600 newest segment-7 records, Frov
  is exact in 134 and Frov2 in 332; 32 had 3 or more mismatches to both.
- **Taxonomy:** target 3432193 (*Rotavirus alphagastroenteritidis*; "Rotavirus A", 28875, lies
  under it). Near neighbours: the ten other named rotavirus species.
- **Oligo design (QC-only run):** four review points, no limit crossed: GC-rich 3' ends of
  both forward primers, a 33-nt probe, probe Tm 4.8-5.1 C above the primers.

[^assay-file]: docs/examples/rotavirus_a_nsp3.yaml (provenance and checks in its header)
