---
type: Assay
title: Neisseria gonorrhoeae RPA-LUNAS
description: An RPA-LUNAS test for N. gonorrhoeae (RPA primers FW3 and RV3, Cas9 sgRNA target A1' entered as the probe), used only as a sequence check - where the oligos bind and with which mismatches; the TaqMan classes, statuses and oligo limits do not apply; no live run.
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
- **QC-only run:** it flags the primer Tm, the amplicon length and a hairpin of A1' as a DNA
  oligo. Those are TaqMan checks, which do not apply here.

# A sequence check, not a PCR evaluation

LUNAS amplifies the target by RPA (about 40 C) and detects it with two dCas9 split-luciferase
sensors, each guided by its own sgRNA (de Stigter et al., ACS Sensors 2026, supplied by the
user). A1' is an sgRNA sequence (the user, 2026-12-11), entered as the 'probe' so that the tool
locates its site.

The user wants the record only for the sequences: the binding sites and their mismatches. Read
them in:

- Part B, "Where the target differs from the oligos";
- the whole-fragment tables;
- the workbook sheets "Oligo variants", "Mismatch positions", "Fragment variants" and
  "Off-target sites".

Do not use the classes, statuses and TaqMan oligo checks: they are not about RPA or dCas9.

The paper's own *N. gonorrhoeae* guides (dcmH, NG008 and NG004) were not compared, because their
sequences are in its Supporting Information. A second sgRNA, as LUNAS uses two, was not given.

# Tiers

Suggested 2026-12-11, the user's to change:

1. **Near neighbours:** *N. meningitidis* (487).[^ng]
2. **Commensal Neisseria and other Neisseriaceae:** eight *Neisseria* species, plus
   *Kingella*, *Eikenella* and *Moraxella catarrhalis*.
3. **Other organisms of urogenital, rectal and pharyngeal specimens:** including the other STI
   pathogens.

Human DNA is the background.

# Open

- **The second sgRNA:** not given yet.
- **PAM:** whether A1' includes it (it ends in AGG).
- **Live runs:** none yet.

[^assay-file]: docs/examples/neisseria_gonorrhoeae_rpa_lunas.yaml (provenance and checks in its header)
[^ng]: Neisseria gonorrhoeae (two probes), the PCR example with the same target
