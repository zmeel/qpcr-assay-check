---
type: Session
title: "Campylobacter duplex assay files"
description: "Session log of 2026-12-07."
tags: [session]
session_date: 2026-12-07
session_label: "2026-12-07"
generated: { by: claude-code/agent, at: 2026-12-07T14:00:00Z }
---

# 2026-12-07: Campylobacter duplex assay files

- **The request** (in Dutch): an assay setup for the laboratory's Campylobacter duplex, an LDT.
  - **The two PCRs:** a *Campylobacter* spp. PCR (VIC, MGB probe) that should detect the main
    human *Campylobacter* pathogens, and a *C. jejuni* PCR (FAM/TAMRA) that should detect only
    *C. jejuni*.
  - **Protocol:** annealing at 60 C, the standard ABI program.
  - The tiers were left to Claude.
- **Built** ([assay](../assays/campylobacter-duplex.md)): three example files.
  - `campylobacter_spp_duplex.yaml`: target the genus.
  - `campylobacter_jejuni_duplex.yaml`: target *C. jejuni*.
  - `campylobacter_duplex_mix.yaml`: all six oligos, for `--qc-only`.

  One file per target, because the tool judges a file against one target and its variant
  analysis reads only a file's first region.
- **Checked:**
  - all oligos are exact in their supplied references;
  - `qpcr-assay-check validate` passes for all three files;
  - QC-only runs of all three: Review on GC content, a 5-base run, probe length and Tm
    differences; no hairpin or dimer flagged, also across the PCRs.
- **Found:** the oligo QC of a file with two regions still uses the first region's reference
  and compares probes with all primers. This gives three false "not found" site checks and wide
  Tm-difference ranges in the mix file; noted in its header. A fix (QC per region) is offered
  to the user, not built.
- **Open, for the user:**
  - live runs of the two single-target files, which also resolve the six taxids that are not
    yet checked;
  - whether the genus is the right target for the spp. PCR;
  - whether to make the QC region-aware.

# Related

- [Campylobacter duplex](../assays/campylobacter-duplex.md)
