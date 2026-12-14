---
type: Session
title: "N. gonorrhoeae RPA-LUNAS assay file"
description: "Session log of 2026-12-11."
tags: [session]
session_date: 2026-12-11
session_label: "2026-12-11"
generated: { by: claude-code/agent, at: 2026-12-11T14:00:00Z }
---

# 2026-12-11: N. gonorrhoeae RPA-LUNAS assay file

- **The request:** an assay file for an RPA-LUNAS test that should detect only *N. gonorrhoeae*.
  The user supplied the primers FW3 and RV3, probe A1', and a 211-nt reference based on
  CP145052.1 (WHO_F_2024).
- **Built:** `docs/examples/neisseria_gonorrhoeae_rpa_lunas.yaml`
  ([assay](../assays/neisseria-gonorrhoeae-rpa-lunas.md)).
  - All oligos are exact in the reference; the amplicon is 211 bp.
  - The probe is written A1-prime, because oligo names take no apostrophe.
  - Tiers: *N. meningitidis*; commensal *Neisseria* and Neisseriaceae; other organisms of
    urogenital, rectal and pharyngeal specimens.
- **RPA is not PCR.** The file's header says what carries over: binding sites and amplicons.
  The Taq-based mismatch classes and the PCR Tm limits do not. The reaction temperature is a
  placeholder (60 C).
- **Checked:**
  - `validate` passes;
  - QC-only run: Exceeds limit on the PCR Tm limits (primers 72-74 C), as expected for RPA
    oligos;
  - the probe forms a hairpin with a predicted Tm of 61 C;
  - ruff, ruff format and `pytest -m "not live"` pass.
- **Open, for the user:**
  - the RPA reaction temperature;
  - RPA-appropriate oligo limits, if wanted;
  - the probe's label and read-out chemistry.

- **Correction by the user**, with the two LUNAS papers (de Stigter et al. 2026, ACS Sensors and
  Angewandte Chemie): it is not a PCR. A1' is the Cas9 sgRNA sequence, and the tool is to check
  only the sequences (mismatches), not the consequences. No new code.
  - The file's header now says so, says where in the record the mismatches are, and says which
    parts to ignore.
  - The PAM reading of A1' (−1/−2 GG) is noted as general Cas9 knowledge, not confirmed.
  - Open: the second sgRNA, and whether A1' includes the PAM.

- **First run** (2026-12-11 22:48Z; [run](../runs/neisseria-rpa-lunas-2026-12-11.md)):
  - all three sites are perfect in nearly all of the 4,285 genomes with the region;
  - the region is cut by a contig end in 15,714 of 20,000 assemblies;
  - *N. lactamica* carries FW3 and A1' perfectly; RV3 was not found there.

- **Site maps** (user, 2026-12-12: "The bars on the graph should be larger"):
  - the maps now share one scale, topped at the largest share rounded up, printed on the axis;
  - for this run: 0.05%, so FW3's 2 of 4,285 genomes fill the plot.

- **Second run** (2026-12-13, coverage complete):
  - three sites perfect in more than 99.8% of the 9,928 genomes with the whole region;
  - the region is cut by a contig end in 81% of the assemblies;
  - the check for the opposite primer is cut at 1,000 sites;
  - the record shows "commit not known" (the GUI image was built without the commit; the code
    is a9adfa3 by fingerprint).

# Related

- [N. gonorrhoeae RPA-LUNAS](../assays/neisseria-gonorrhoeae-rpa-lunas.md)
