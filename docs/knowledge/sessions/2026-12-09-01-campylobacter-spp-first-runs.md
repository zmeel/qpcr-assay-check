---
type: Session
title: "Campylobacter spp.: the first live runs"
description: "Session log of 2026-12-09."
tags: [session]
session_date: 2026-12-09
session_label: "2026-12-09"
generated: { by: claude-code/agent, at: 2026-12-09T10:00:00Z }
---

# 2026-12-09: Campylobacter spp., the first live runs

- **The record.** The user's report after several runs
  ([run](../runs/campylobacter-spp-2026-12-09.md)).
  - **Exceeds limit:** *Helicobacter* and *Arcobacter* 16S amplicons detected by the probe.
  - **Missed:** *C. fetus*, *C. concisus*, *C. hyointestinalis*, *C. ureolyticus* and others,
    at the MGB probe's 3′ end.
  - **Coverage:** 100,000 of 166,584 assemblies; still Incomplete.
- **Fixed:** the "not assessed yet" and "could not be downloaded" lines printed their counts
  without thousands separators ("66535 of 166584").
- **Open, for the user:**
  - whether the spp. PCR has to detect *C. fetus* and the other species it misses;
  - *Helicobacter* and *Arcobacter* cross-detection;
  - about four more runs for full coverage;
  - raising `max_sites_per_query`;
  - the C. jejuni and mix runs.

- **C. fetus must be detected** (user). Advisor asked
  ([advice](../../reviews/2026-12-09-c-fetus-advisor.md)).
  - **The advice:**
    - first test the current duplex with C. fetus reference strains;
    - if needed, a second VIC MGB probe for the C. fetus site variant. It would also detect
      the C. concisus group and puts more weight on the primers for H. cinaedi and
      H. fennelliae;
    - or a separate C. fetus PCR.
  - **Checked before reporting:**
    - the candidate is Camspp-P with the record's two site changes, CTCCATCTCGCGA: GC 8/13,
      and its 3′ end TCGCGA is self-complementary;
    - the five C. fetus RefSeq 16S records in the advisor's table carry that site.
  - Nothing built: the user decides.

- **2026-12-14:** the user sent the run with coverage complete and a colleague's BLAST analysis to
  compare ([run](../runs/campylobacter-spp-2026-12-09.md)).
  - Both find the same probe variant (−8, −1) and the same primer positions.
  - The shares differ because the datasets differ.
  - Suggestion 1 still leaves *C. fetus* with a mismatch at −7, under the MGB; suggestion 2
    (with Y) matches it.

# Related

- [Campylobacter spp. run of 2026-12-09](../runs/campylobacter-spp-2026-12-09.md)
