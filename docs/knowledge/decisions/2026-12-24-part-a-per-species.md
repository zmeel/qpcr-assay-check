---
type: Decision
title: "Part A per species: detection per species and off-target amplicons per species"
description: "Part A shows target detection per species (all genomes with the whole region, by the outcome of their combination) and a table of the off-target species with an amplicon, those the probe detects first; the year figure in Part A puts the years before the status window into one bar."
tags: [decision, report]
status: draft
decided_on: 2026-12-24
generated: { by: claude-code/agent, at: 2026-12-24T16:00:00Z }
sources:
  - id: review
    resource: ../../reviews/2026-12-24-report-design-review.md
    title: "Design review of the report (2026-12-24)"
  - id: code
    resource: ../../../src/qpcr_assay_check/report/figures.py
    title: "src/qpcr_assay_check/report/figures.py (species_counts, species_bars, year_bars)"
---

# Decision

Step A of the design review, built at the user's request ("Build step A"):[^review]

- **Detection per species** (Part A, above the year figure).
  - **What it counts:** one bar per species for every genome with the whole region, all years
    (not only the status window), by the outcome of its combination of sites.
  - **Species:** genus and epithet from the organism name ("Campylobacter fetus subsp.
    venerealis" counts as *C. fetus*). Names that are no binomial, such as viruses, count
    without their strain in brackets.
  - **Undetermined:** drafts possibly unassembled count as undetermined, shared over a
    combination's organisms, as in the whole-fragment table.
  - **When shown:** only when the genomes fall into two species or more.
  - **Rows:** the five largest species, every other species with 10 or more genomes not
    detected, at most 10 bars, the rest one bar. The genus is shortened ("C. fetus") when all
    shown share it.
  - **Workbook:** sheet "Detection per species" holds every species.[^code]
- **The year figure in Part A** puts the years before the status window into one bar; the
  undated records and the window years stay. Part B keeps every year.
- **Off-target amplicons per species** (Part A, before "Where the target differs").
  - **Rows:** one per species with a predicted amplicon: primer sites (critical / warning),
    amplicons and records, detected by the probe.
  - **Order:** the probe's detections first. At most 5 rows; the rest are one line. Out-of-scope
    tiers are left out.

# Who and why

The design review found two messages without a picture:
- "99.2% detectable" hid that *C. fetus* and *C. concisus* are missed;
- the Part A dot named the closest primer site (*Helicobacter canis*, no amplicon), while the
  species the probe detects did not stand out.

The user: "Build step A". One deviation from the review: the year figure stays in Part A, in a
compact form, because the status is computed over that window.

# Effect

Checked on the test fixture with three species names: the sign-off stays on 2 A4 pages and no
table is wider than the page. On a real multi-species record, such as Campylobacter, Part A
grows by up to 10 bars and 5 rows, and shrinks by the years before the window; to be seen on
the user's next run.

[^review]: Design review of the report (2026-12-24)
[^code]: src/qpcr_assay_check/report/figures.py (species_counts, species_bars, year_bars)
