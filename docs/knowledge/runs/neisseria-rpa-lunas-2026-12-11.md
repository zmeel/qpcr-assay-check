---
type: Run
title: N. gonorrhoeae RPA-LUNAS, 2026-12-11 (first run) and 2026-12-13 (coverage complete)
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

# Second run, 2026-12-13 13:16Z

Inputs hash `a5bcf631...`; code fingerprint `65e77da835f0`, the code of commit `a9adfa3`. The
record says "commit not known": the GUI image was built without the commit.

**Coverage complete:** 52,010 of 52,049 assemblies assessed (39 could not be downloaded).
- The region was found whole in 9,928.
- It was **cut by a contig end in 42,052** (81%). Of the 10,279 genomes collected 2023-2026,
  8,123 are undetermined, so inclusivity stays Incomplete (more than 25% undetermined).

**Target sequences**, in the 9,928 genomes:

| Oligo | Perfect | Other |
|---|---|---|
| FW3 | 9,924 | 4 with 1 mismatch |
| A1' | 9,913 | 12 tolerated, 2 at risk, 1 indeterminate |
| RV3 | 9,925 | 3 changed |

- **Four genomes with no fully matching copy:**
  - GCA_030543205.1 (contig): RV3 heavily changed, with deletions; A1' −4 and −7; FW3 −5;
  - GCA_058716805.1: A1' −2 G-T;
  - GCF_900454075.1: RV3 poly-T run 5→4;
  - GCA_986496985.1 (complete): A1' insertion between −7 and −6.
- **Site maps:** scale 0-0.2%.

**Off-target sequences:** as in the first run, now without the site cap.
- *N. lactamica*: FW3 and A1' perfect, no RV3 site, no amplicon.
- *N. meningitidis*: A1' −4/−7.
- *E. coli* (6,425 sites): A1' 3 mismatches.
- *H. influenzae* (124 sites): A1' 5 mismatches.
- *Eikenella corrodens*: A1' 3 mismatches and 1 gap.
- *N. mucosa*: RV3 4 mismatches and 1 gap.
- *N. sicca*: A1' 5 mismatches and 1 gap.
- No amplicon in any tier.

**Still Incomplete:** the check for the opposite primer covered only 1,000 of 2,507 off-target
primer sites (`partner_scan_max_windows`).

# Related

- [N. gonorrhoeae RPA-LUNAS](../assays/neisseria-gonorrhoeae-rpa-lunas.md)

[^report]: Report of the 22:48Z run
[^assay]: N. gonorrhoeae RPA-LUNAS
