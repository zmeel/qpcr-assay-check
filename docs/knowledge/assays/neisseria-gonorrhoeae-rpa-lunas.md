---
type: Assay
title: Neisseria gonorrhoeae RPA-LUNAS
description: An isothermal RPA test for N. gonorrhoeae (FW3, RV3, probe A1'), evaluated with the TaqMan model - binding sites and amplicons carry over, the Taq-based mismatch classes and the PCR Tm limits do not; reaction temperature not yet given; no live run.
resource: ../../examples/neisseria_gonorrhoeae_rpa_lunas.yaml
tags: [assay, example, DNA, bacterium, rpa]
status: draft
generated: { by: claude-code/agent, at: 2026-12-11T14:00:00Z }
sources:
  - id: assay-file
    resource: ../../examples/neisseria_gonorrhoeae_rpa_lunas.yaml
    title: docs/examples/neisseria_gonorrhoeae_rpa_lunas.yaml (provenance and checks in its header)
  - id: ng
    resource: neisseria-gonorrhoeae-two-probes.md
    title: Neisseria gonorrhoeae (two probes), the PCR example with the same target
  - id: session
    resource: ../sessions/2026-12-11-01-neisseria-rpa-lunas.md
    title: "Session 2026-12-11: N. gonorrhoeae RPA-LUNAS assay file"
---

# Provenance

Oligos FW3, RV3 and probe A1' (written A1-prime: oligo names take no apostrophe) and a 211-nt
reference based on GenBank CP145052.1 (WHO_F_2024) were supplied by the user on 2026-12-11. No
publication or kit insert was given.[^assay-file]

# Design (offline, against the supplied reference)

- **Positions:** FW3 at 1-30, the probe at 100-122 (sense strand) and the RV3 site at 182-211,
  all exact; a 211 bp amplicon.
- **QC-only run:**
  - the primer Tm (72-74 C) and the amplicon length are outside the TaqMan limits, as expected
    for RPA oligos;
  - the probe forms a hairpin with a predicted Tm of 61 C. That would be stable at any RPA
    temperature.

# RPA, not PCR

The tool models TaqMan PCR. Binding sites, mismatches and possible amplicons carry over. The
mismatch classes (Taq polymerase data) and the oligo limits do not carry over as such. The
reaction temperature is a placeholder (60 C) until the laboratory gives its RPA temperature.

# Tiers

Suggested 2026-12-11, the user's to change:

1. **Near neighbours:** *N. meningitidis* (487).[^ng]
2. **Commensal Neisseria and other Neisseriaceae:** eight *Neisseria* species, plus
   *Kingella*, *Eikenella* and *Moraxella catarrhalis*.
3. **Other organisms of urogenital, rectal and pharyngeal specimens:** including the other STI
   pathogens.

Human DNA is the background.

# Open

- **RPA reaction temperature:** not given yet.
- **Oligo limits:** whether to set RPA-appropriate limits.
- **Probe:** the label and read-out chemistry.
- **Live runs:** none yet.

[^assay-file]: docs/examples/neisseria_gonorrhoeae_rpa_lunas.yaml (provenance and checks in its header)
[^ng]: Neisseria gonorrhoeae (two probes), the PCR example with the same target
