---
type: Run
title: N. gonorrhoeae RPA-LUNAS, 2026-12-11 (22:48Z, first run)
description: "First run of the RPA-LUNAS sequence check (commit 500f1df): FW3, A1' and RV3 perfect in 4,283 of 4,285 genomes with the region; the region is cut by a contig end in 15,714 of the 20,000 assemblies assessed; N. lactamica (4 records) carries FW3 and A1' perfectly, RV3 not found there."
tags: [run, neisseria, lunas]
status: draft
stale_after: 2027-03-12T00:00:00Z
generated: { by: claude-code/agent, at: 2026-12-12T10:00:00Z }
sources:
  - id: report
    resource: the user's report of run 2026-12-11T22:48:01Z (neisseria-gonorrhoeae-rpa-lunas-…-ce683b01, uploaded in the session of 2026-12-12, not in the repository)
    title: Report of the 22:48Z run
  - id: assay
    resource: ../assays/neisseria-gonorrhoeae-rpa-lunas.md
    title: N. gonorrhoeae RPA-LUNAS
---

# Run

Inputs hash `ce683b01...`, commit `500f1df`. This is a sequence check only: the TaqMan classes,
statuses and oligo limits do not apply to RPA-LUNAS.[^assay]

**Target sequences:** 4,285 genomes with the region.[^report]
- **FW3:** 4,283 perfect; 2 with 1 mismatch.
- **RV3:** all 4,285 perfect.
- **A1':** 4,283 perfect, and two variants:
  - one genome (contig) with −2 G-T, in the PAM's GG if A1' includes the PAM;
  - one complete genome with an insertion between −7 and −6.
- Two genomes carry two copies of the region; the rest carry one.

**Coverage:** 20,000 of 52,049 assemblies assessed (about two more runs).
- The region was found in 4,285.
- It was **cut by a contig end in 15,714**: draft assemblies break at or near this region. Of
  the 7,570 genomes collected 2023-2026, 5,964 are therefore undetermined.

**Off-target sequences:**
- ***N. lactamica*** (4 records; e.g. CP019894.1, LR590477.1): FW3 and A1' perfect (0
  mismatches). No RV3 site was reported, so no amplicon is predicted; discrimination rests on
  RV3 alone.
- ***N. meningitidis*:**
  - A1' with 2 mismatches, at −4 and −7, PAM intact;
  - FW3 with 1 mismatch at −5.
- ***E. coli*** (1,858 sites): A1' with 3 mismatches, at −6, −15 and −23, PAM intact.
- **Human:** A1' with 2 mismatches at −1 and −2, the PAM's GG.
- ***N. cinerea*:** A1' with 5 mismatches and 1 gap.
- **No site:** 19 organisms, including the other commensal *Neisseria*.

**Caps:**
- **Clinical organism list:** A1' had 5,680 relevant alignments, of which 2,248 were checked;
  RV3 had 16,441, of which 4,000 were checked. Most are *E. coli* hits.
- **Background:** FW3 was cut at 2,000.

# Related

- [N. gonorrhoeae RPA-LUNAS](../assays/neisseria-gonorrhoeae-rpa-lunas.md)

[^report]: Report of the 22:48Z run
[^assay]: N. gonorrhoeae RPA-LUNAS
