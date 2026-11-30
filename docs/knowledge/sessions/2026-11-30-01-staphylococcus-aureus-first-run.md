---
type: Session
title: "S. aureus: the first live run, and the report for long oligos"
description: "Session log of 2026-11-30."
tags: [session]
session_date: 2026-11-30
session_label: "2026-11-30"
generated: { by: claude-code/agent, at: 2026-11-30T16:00:00Z }
---

# 2026-11-30: S. aureus, the first live run

- **The record.** The user's first live S. aureus run on v2.3.0
  ([run](../runs/staphylococcus-aureus-2026-11-30.md)).
  - **Exceeds limit:** 22 *S. argenteus* amplicons, all detected by the probe.
  - **Clinical organism list:** Incomplete.
  - **Inclusivity and coverage:** No flags (99.8%).
- **Found in the report, fixed:**
  - **Variant tables too wide:** with 26 + 31 + 32 nt they were 55-80 px wider than A4, so the
    browser printed the whole record about 10% smaller. The alignments now get a smaller font
    for long oligos (`alignment_pt`: 6.5 pt up to 72 bases over the three sites, never below
    5.4 pt). Influenza A, HSV-1 and HSV-2 keep 6.5 pt.
  - **Four sign-off lines for one cut:** "Only the N strongest alignments checked for X" did
    not merge, because the count was in the wording. The count now goes with the oligo
    ("… for Martineau2 (2,547), Martineau (4,000) …"), on the sign-off and in the status cell.
  - **Narrow status-table columns:** Scope and Result were squeezed to one word a line. They
    now keep 16% each in print, and the figure column 26%.
- **Checked:**
  - a simulation on the user's HTML (new stylesheet, the alignment font, the merged lines):
    full-size print, no table wider than A4;
  - influenza A, HSV-1 and HSV-2 unchanged at 14, 15 and 12 pages;
  - ruff, ruff format and `pytest -m "not live"` pass.
- **Open, for the user:**
  - Part A of S. aureus still ends with the decision box on page 3; the record is 17 pages at
    full size;
  - whether *S. argenteus* should be detected;
  - the 94 genomes with deletions at all three sites;
  - raising `max_sites_per_query` and `search.hitlist_size` for the clinical organism list.

# Related

- [S. aureus run of 2026-11-30](../runs/staphylococcus-aureus-2026-11-30.md)
