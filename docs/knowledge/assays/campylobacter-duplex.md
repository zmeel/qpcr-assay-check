---
type: Assay
title: Campylobacter duplex (Campylobacter spp. VIC/MGB + C. jejuni FAM/TAMRA)
description: The laboratory's Campylobacter duplex LDT, set up as three files - one per PCR for the full run (genus Campylobacter; C. jejuni) and one mix file for the oligo design of all six oligos together; supplied by the user, no publication, no live run yet.
resource: ../../examples/campylobacter_spp_duplex.yaml
tags: [assay, example, DNA, bacterium, duplex]
status: draft
generated: { by: claude-code/agent, at: 2026-12-07T14:00:00Z }
sources:
  - id: spp
    resource: ../../examples/campylobacter_spp_duplex.yaml
    title: docs/examples/campylobacter_spp_duplex.yaml (provenance and checks in its header)
  - id: jejuni
    resource: ../../examples/campylobacter_jejuni_duplex.yaml
    title: docs/examples/campylobacter_jejuni_duplex.yaml
  - id: mix
    resource: ../../examples/campylobacter_duplex_mix.yaml
    title: docs/examples/campylobacter_duplex_mix.yaml (oligo design of the mix)
  - id: panels
    resource: ../../clinical_pathogen_panels.md
    title: docs/clinical_pathogen_panels.md (C. jejuni 197 and C. coli 195, resolved live 2026-09-23)
  - id: session
    resource: ../sessions/2026-12-07-01-campylobacter-duplex.md
    title: "Session 2026-12-07: Campylobacter duplex assay files"
---

# Provenance

Sequences, labels, reference fragments, the intended targets and the protocol (annealing 60 C,
the standard ABI program) supplied by the user on 2026-12-07 for a laboratory-developed test.
No publication or kit insert was given, so nothing was checked against one.[^spp]

# Why three files

The tool judges inclusivity and off-target specificity against one target per file, and its
variant analysis reads only the first region of a file with several. So:

- **Campylobacter spp.** (VIC, 13-mer MGB probe, NFQ quencher): target the genus *Campylobacter*.
  The tiers are the closest genera, *Helicobacter* and *Arcobacter*, as near neighbours, and the
  enteric pathogens and stool flora of a gastrointestinal panel.[^spp]
- **C. jejuni** (FAM/TAMRA, linear probe): target *C. jejuni* (197).[^panels] The tiers are
  *C. coli* (195), *C. upsaliensis*, *C. helveticus* and *C. lari* as near neighbours, then the
  other human *Campylobacter* species, *Arcobacter* and *Helicobacter*, and the GI panel.[^jejuni]
- **The mix** (`--qc-only`): Tm, GC and runs of all six oligos, and hairpins and dimers across
  the two PCRs.[^mix]

# Design (offline, against the supplied references)

- **Campylobacter spp.:** forward primer at 2-24, probe at 26-38 (antisense), reverse primer
  site at 41-67, all exact; a 66 bp amplicon. The reference has one base before the forward
  primer.
- **C. jejuni:** forward primer at 1-26, probe at 28-51 (antisense), reverse primer site at
  54-78, all exact; a 78 bp amplicon.
- **QC-only previews (2026-12-07):** Review in all three files. No hairpin or dimer is flagged,
  also across the two PCRs.
  - GC content is under the preferred range for three primers.
  - Camjej-F has a run of 5 identical bases.
  - Camspp-P is a 13-mer MGB probe: short, and its nearest-neighbour Tm (55.5 C) does not model
    the MGB.
  - Camjej-P is 2.1 C above the mean primer Tm.
  - In the mix file, the site checks of the three Camjej oligos and the probe-to-primer Tm
    differences are artefacts: the QC does not yet use each oligo's own region.

# Open

- **Taxids:** the genus *Campylobacter* (194), *Helicobacter* (209), *Arcobacter* (28196),
  *C. upsaliensis* (28080), *C. helveticus* (28079) and *C. lari* (201) are from Claude's
  knowledge and not resolved live; a live run checks them.
- **Live runs:** Campylobacter spp. on 2026-12-09
  ([run](../runs/campylobacter-spp-2026-12-09.md)). The amplicon lies in the 16S rRNA gene. The
  probe misses *C. fetus*, *C. concisus*, *C. hyointestinalis* and *C. ureolyticus*, and detects
  some *Helicobacter* and *Arcobacter* 16S records. The C. jejuni file has not been run yet.

[^spp]: docs/examples/campylobacter_spp_duplex.yaml (provenance and checks in its header)
[^jejuni]: docs/examples/campylobacter_jejuni_duplex.yaml
[^mix]: docs/examples/campylobacter_duplex_mix.yaml (oligo design of the mix)
[^panels]: docs/clinical_pathogen_panels.md (C. jejuni 197 and C. coli 195, resolved live 2026-09-23)
