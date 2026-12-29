---
type: Assay
title: Rotavirus A, NSP3 (LUMC assay, NED)
description: The laboratory's faecal rotavirus A RT-PCR - two forward primers (two forms of a published degenerate NSP3 primer), one reverse primer and a 33-nt NED/BHQ2 probe at the 3' end of segment 7, 84 bp; supplied by the user from the laboratory's oligo table, first run 2026-12-29.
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

# First run (2026-12-29) and the exclusion

- **Off-target, false alarm:** 29 rotavirus C amplicons, all detected by the probe, were on
  records named "Porcine rotavirus" (10913). NCBI files that name under rotavirus C, but its
  records are rotavirus A: 0-1 mismatches to Frov2, Rrov and the probe, and known rotavirus A
  strains (OSU, G11). The rotavirus C RefSeq has 9-15 mismatches per oligo.
- **Fix:** the user chose a code exclusion. The file's `off_target_exclude` leaves 10913 out
  of the searches; rotavirus C is still searched, NOT 10913.
- **Settings after run 1** (the user, "Apply all three"):
  - status by release year;
  - `max_sites_per_query` 6,000;
  - at most 4 taxa per BLAST search, because the clinical organism list's hit list was full.

  Report: no species figure, because the record names are not species.
- **Second run** (20261229T130837Z, code d2f9414, before the three settings):
  - near neighbours: no amplicon and No flags, 7 relevant hits;
  - overall Incomplete, from Exceeds limit;
  - sign-off on 2 A4 pages, 15 pages in all;
  - the record did not yet name the exclusion; fixed in the report.
- **Detection, all years:** 91.1% of 2,354 records detectable, 5.3% at risk, 1.8% likely
  failure. Inclusivity was Incomplete: 95 records collected 2023-2026, 100 needed.

[^assay-file]: docs/examples/rotavirus_a_nsp3.yaml (provenance and checks in its header)
