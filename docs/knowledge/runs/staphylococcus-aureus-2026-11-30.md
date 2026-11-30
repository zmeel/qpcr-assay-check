---
type: Run
title: S. aureus realT Martineau, 2026-11-30 (14:51Z, v2.3.0)
description: "First live run of the S. aureus assay (v2.3.0, commit 8647754): Exceeds limit, 22 S. argenteus amplicons detected by the probe; clinical organism list Incomplete (site and hit-list caps); background Review; inclusivity No flags (99.8% of 11,844 genomes collected 2023-2026); coverage No flags."
tags: [run, staphylococcus]
status: draft
stale_after: 2027-03-01T00:00:00Z
generated: { by: claude-code/agent, at: 2026-11-30T16:00:00Z }
sources:
  - id: report
    resource: the user's report of run 2026-11-30T14:51:51Z (staphylococcus-aureus-realt-martineau-two-probes-…-3b9e838f, uploaded in the session of 2026-11-30, not in the repository)
    title: Report of the 14:51Z run
  - id: assay
    resource: ../assays/staphylococcus-aureus-martineau.md
    title: S. aureus, realT Martineau
---

# Run

Inputs hash `3b9e838f...`, qpcr-assay-check v2.3.0, commit `8647754`. Oligo design was carried
over from the record of 2026-11-27.[^report]

**Exceeds limit**, from the near neighbours:
- **Staphylococcus argenteus:** 22 amplicons (112 bp), all 22 detected by the probe. The
  closest is on OV648025.1 with 6 primer mismatches in all; the closest forward site has 3
  mismatches and 11 clean 3′ nt.
- **Staphylococcus schweitzeri:** a critical forward site (3 mismatches, 9 clean 3′ nt), no
  amplicon.

Whether *S. argenteus* should be detected is the laboratory's decision; it was open since the
assay file was written.[^assay]

**Incomplete:** the clinical organism list (33 of 33 names resolved).
- For all four oligos, only the strongest alignments were checked (max_sites_per_query): 2,547
  for Martineau2, 4,000 for Martineau, 3,397 for realT-Martineau-F and 3,970 for
  realT-Martineau-R.
- The BLAST hit list was full for realT-Martineau-F (search.hitlist_size).
- No amplicon was found in this tier, but the caps leave weaker sites unassessed.

**Review:**
- **Background** (human): 3 warning primer sites without an amplicon. The closest is forward,
  with 4 mismatches and 3 clean 3′ nt.
- **Oligo design:** 9 checks outside the preferred range, and 2 of 22 hairpins and dimers
  flagged. Martineau2 has 2 mismatches against the reference.

**No flags:**
- **Inclusivity:** 99.8% of 11,844 genomes collected 2023–2026 are detectable; 17 at risk, 4
  likely failure, 1 undetermined.
- **Coverage:** 141,010 assemblies listed and 140,900 assessed.
  - The region was found in 138,583.
  - 110 could not be downloaded.
  - 2,288 hold only related regions, not the target.

**Needs attention:** 47 combinations, 208 records (0.15%), 6 listed. The most frequent is in 94
genomes, mostly scaffold assemblies, with deletions and many mismatches at all three sites
(ΔTm −65 to −104 °C). A region that differs at every site at once may not be the Sa442 target;
the user's check.

**Length:** 16 A4 pages, but the browser printed the record about 10% smaller: the variant
tables were wider than A4. Part A ran to 3 pages.

# Related

- [S. aureus, realT Martineau](../assays/staphylococcus-aureus-martineau.md)

[^report]: Report of the 14:51Z run
[^assay]: S. aureus, realT Martineau
