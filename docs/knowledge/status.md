---
type: Status
title: Current status
description: Where the project stands - what is released, what is on main, the latest runs, what is next and what waits on the user. Read first in every session.
tags: [status]
status: draft
generated: { by: claude-code/agent, at: 2026-12-29T12:00:00Z }
sources:
  - id: changelog
    resource: ../../CHANGELOG.md
    title: CHANGELOG.md
  - id: sessions
    resource: sessions/index.md
    title: Session logs
  - id: open
    resource: open/index.md
    title: Open items
---

# Read this first

At the start of a session read this page, [docs/SPEC.md](../SPEC.md) (authoritative) and the
newest [session pages](sessions/index.md).[^sessions] Before ending a session, update this page and add a
session page (see [About this bundle](about.md)).

# Released

v2.3.0 (2026-11-27): the off-target search tiers and the report after the advisor's
reviews of 2026-11-20 and the user's comments on real records (code fingerprint
`a5386bff54b1ff767d2251366fb27abb458dfc8117d62ad09f62a2565f64f103`). Specificity results
change against 2.2.0. The annotated tag is the user's to set and push.[^changelog]

v2.2.0 (2026-11-17): the analysis after two code reviews and the whole-project evaluation of
2026-11-17; every record names its code (code fingerprint
`b68fa8fe6c8946a15c1bc1bc7a49362b868c1484327fbb56ad9c3d9348e44455`). Off-target and inclusivity
results change against 2.1.0.

v2.1.0 (2026-10-02): the browser interface on top of the v2.0.0 analysis.

# On main, not yet released

Fixes, report changes and example assays since v2.3.0, listed under [Unreleased] in
CHANGELOG.md.[^changelog] Newest: the Docker image installs locked package versions from
`requirements.lock` ([decision](decisions/2026-12-19-locked-image-packages.md)).

# Latest runs

| Assay | Run | Result |
|---|---|---|
| N. gonorrhoeae RPA-LUNAS (sequence check) | [2026-12-13 13:16Z](runs/neisseria-rpa-lunas-2026-12-11.md) | coverage complete: FW3, A1' and RV3 perfect in more than 99.8% of the 9,928 genomes with the whole region; the region is cut by a contig end in 81% of assemblies; N. lactamica carries FW3 and A1' perfectly, RV3 not found there |
| Campylobacter spp. (duplex, VIC) | [2026-12-09 01:07Z](runs/campylobacter-spp-2026-12-09.md) | Exceeds limit: Helicobacter and Arcobacter 16S amplicons detected; 99.2% of 44,452 detectable, but C. fetus, C. concisus, C. hyointestinalis and C. ureolyticus fail at the MGB probe; coverage 100,000 of 166,584 (Incomplete) |
| S. aureus (realT Martineau) | [2026-11-30 14:51Z](runs/staphylococcus-aureus-2026-11-30.md) | first live run, v2.3.0: Exceeds limit, 22 *S. argenteus* amplicons detected by the probe; clinical list Incomplete (site and hit-list caps); inclusivity No flags (99.8% of 11,844 collected 2023-2026) |
| Neisseria | [2026-10-02 21:13Z](runs/neisseria-2026-10-02.md) | all 51,545 genomes; 85.8% by collection year, 89.0% by release; Review |
| Legionella | [2026-10-07 09:48Z](runs/legionella-2026-10-07.md) | Incomplete: 46.1% undetermined; 94.0% of 1,690 collected 2023-2026; first run with the new R9 ladder |
| Legionella | [2026-10-02 13:16Z](runs/legionella-2026-10-02.md) | Incomplete: 46.1% undetermined, mostly regions cut by contig ends |
| Enterovirus | [2026-09-30](runs/enterovirus-2026-09-30.md) | 91.6% detectable; Review; specificity Exceeds limit; predates the MGB rule |
| Entamoeba histolytica | [2026-10-05 12:49Z](runs/entamoeba-2026-10-05-complete.md) | Exceeds limit: products in other Entamoeba species; target 86.4% of 81 records; all 2,345 records assessed, inclusivity Incomplete (few dated records) |
| Giardia lamblia | [2026-10-09 09:45Z](runs/giardia-2026-10-09.md) | complete: all 2,791 records. Exceeds limit, the probe detects G. microti and G. psittaci; 96.0% of 202 records collected 2023-2026, Incomplete on undated records |
| VZV (ORF38) | [2026-11-17 14:31Z](runs/vzv-2026-11-17.md) | coverage complete (2,831 assessed, 1 unavailable); 99.7% of 599 with the region detectable; no off-target product; Exceeds limit on oligo QC only (probe G-form hairpin); inclusivity Incomplete (75 collected 2023-2026) |
| HSV-1 (gG) | [2026-11-25 13:33Z](runs/hsv1-2026-11-25.md) | `max_amplicons: 1000`, `partner_scan_max_windows: 2000`: near neighbours Review (634 HSV-2 amplicons, none detected), the opposite-primer check complete; only gap left: human background cut at 2,000 sites; Exceeds limit on oligo QC only; sign-off 2 pages, record 19. Earlier that day 07:33Z: sign-off 2 A4 pages, record 22. Previous [2026-11-19 11:41Z](runs/hsv1-2026-11-19.md): near neighbours and release axis, Exceeds limit on oligo QC only; inclusivity No flags (96.0% of 223 genomes released 2023-2026); HSV-2 amplified, not detected (500 records, the cap, near-neighbour tier Incomplete); no product in the exclusivity list or human DNA (background Incomplete, 2,000-site cap) |
| HSV-2 (gD) | [2026-11-26 11:40Z](runs/hsv2-2026-11-26.md) | newest code, oligo design carried over: Review from off-target primer sites without an amplicon only (clinical list, human); near neighbours, inclusivity (100.0% of 181 released 2023-2026) and coverage No flags; 12 pages. Previous [2026-11-19 10:45Z](runs/hsv2-2026-11-19b.md): | near neighbours and release axis: Review, from off-target primer sites without a product only (*Listeria*, human); near neighbours No flags (HSV-1 probe sites only, not amplified); inclusivity No flags, 100.0% of 181 genomes released 2023-2026; oligo QC No flags. First run [09:19Z](runs/hsv2-2026-11-19.md): Incomplete |
| Influenza A (matrix) | [2026-11-18 08:15Z](runs/influenza-a-2026-11-18b.md) | v2.2.0 with the re-alignment fix: Exceeds limit, a 141 bp product on ON845595.1 read as detected (a record labelled influenza B whose M fragment is 95% identical to influenza A: most likely mislabelled); inclusivity No flags (99.5% of 72,698) |

# Next, waiting on the user

- **Rotavirus A, NSP3** ([assay](assays/rotavirus-a-nsp3.md)): assay file made 2026-12-29; QC-only
  run done. First run 2026-12-29: the near-neighbour alarm was rotavirus A records filed under
  rotavirus C; left out with the new `off_target_exclude`.
  - **Also applied:** status by release year; higher hit limits and smaller searches for the
    clinical organism list; no species figure when the names are not species.
  - **Second run** (code d2f9414): the exclusion worked; the sign-off is on 2 pages.
  - **Next:** rerun after `git pull` and `scripts/build_gui.sh`; the NAS lacked the three
    settings and the report's note on the exclusion.
- Report design review (2026-12-24, [review](../reviews/2026-12-24-report-design-review.md)):
  step 1 (errors, colour, print) and step A (Part A per species) built.
  - **Second review** ([review](../reviews/2026-12-24-report-design-review-2.md)): points 2,
    4, 5 and 6 built.
    - **Point 3 and the year figure:** both moved to Part B (user: "Move both to Part B"); the
      Campylobacter sign-off fits 2 pages again.
    - **Your decision:** point 1, a largely missed species as a finding. *C. fetus*,
      *C. concisus*, *C. hyointestinalis*, *C. hepaticus* and *C. ureolyticus* are nearly all
      likely failure.
  - **Next, if wanted:** D and E, item by item.
  - **Check on the next Campylobacter run:** the length of Part A.
  - **Your decision:** shortening the "Detectable" rows and the table under the off-target map
    reverses earlier decisions.
- N. gonorrhoeae RPA-LUNAS (2026-12-11; [assay](assays/neisseria-gonorrhoeae-rpa-lunas.md)): example file
  built, as a sequence check only: A1' is a Cas9 sgRNA target site, not a probe; ignore the
  TaqMan classes and limits. Open: the second sgRNA, and whether A1' includes the PAM. No live
  run yet.
- Campylobacter duplex (LDT, 2026-12-07; [assay](assays/campylobacter-duplex.md)): three
  example files, one per PCR (*Campylobacter* spp., *C. jejuni*) and one for the oligo design of
  the mix (`--qc-only`).
  - **Campylobacter spp.:** first runs 2026-12-09 ([run](runs/campylobacter-spp-2026-12-09.md)).
    - **To decide:** whether *C. fetus*, *C. concisus*, *C. hyointestinalis* and
      *C. ureolyticus*, which fail at the MGB probe, must be detected.
    - **Off-target:** *Helicobacter* and *Arcobacter* cross-detection (16S).
    - **Coverage:** about four more runs.
  - **Next:** live runs of the C. jejuni file and of the mix (`--qc-only`).
  - **Open:** whether to make the oligo QC region-aware (the mix file shows three false "not
    found" site checks).
- S. aureus (realT Martineau): first live run 2026-11-30 ([run](runs/staphylococcus-aureus-2026-11-30.md)).
  - **Decide:** whether *S. argenteus* should be detected (22 amplicons, all detected: the
    Exceeds limit).
  - **Check:** the 94 genomes with deletions at all three sites (possibly not the Sa442 region).
  - **Clinical organism list Incomplete:** raise `max_sites_per_query` and
    `search.hitlist_size`, or accept the gap.
  - **Sign-off:** at full size it ends with the decision box on page 3.
- S. aureus (realT Martineau, Sa442; [assay](assays/staphylococcus-aureus-martineau.md)): assay
  file added 2026-11-27, primers checked against the paper, not yet run. Open: a first live run
  (it also resolves the near-neighbour taxids), and whether *S. argenteus* and *S. schweitzeri*
  should be detected or not.

- VZV (ORF38): runs 2026-10-23 and 2026-11-17 ([latest](runs/vzv-2026-11-17.md)): 99.7% detectable, no
  off-target product. The probe's G form (Oka lineage, 10.5% of the records, the vaccine strain
  among them) folds into a hairpin: worth a wet-lab check on an Oka template. Since 2026-11-19
  `status_axis: release` (user, in the GUI; mirrored in the assay file: 109 records released
  2023-2026, 75 collected) and near neighbours named; not yet rerun.
- HSV-2 detection (gD): rerun 2026-11-26 on the newest code ([run](runs/hsv2-2026-11-26.md)):
  Review, from off-target primer sites without an amplicon only; every other row No flags. For
  the laboratory to review and sign.
- HSV-1 detection (gG, Ryncarz 1999 oligos): rerun on the newest code
  ([run](runs/hsv1-2026-11-25.md)), with `max_amplicons: 1000` and
  `partner_scan_max_windows: 2000`.
  - **Exceeds limit:** on primer Tm only.
  - **Near neighbours:** Review (634 HSV-2 amplicons, none detected).
  - **Inclusivity:** No flags.
  - **Only gap:** the human background, where two queries are cut at 2,000 sites. Raise
    `max_sites_per_query`, or accept the gap in the reviewer's decision.
  - **Still to check:** the forward primer's 2nd base (C in the paper, T in both reference
    genomes) against the laboratory's order sheet.

- Tiers review taken up in full (2026-11-20). Rerun HSV-1, HSV-2 and VZV on the new code (the
  NAS needs `git pull` and the GUI `scripts/build_gui.sh`). Expected for HSV-1: the 500 HSV-2
  products now get their probe re-aligned (own budget), but the near-neighbour tier stays
  Incomplete at the 500-product cap, as near neighbours are a cautious tier where a gapped probe
  site could bind unreported; raise `max_amplicons` for HSV-1, or take near neighbours out of
  `cautious_tiers`, if that is not wanted. The new `eukaryote_taxids` default 2759 is Eukaryota
  (confirmed by the user, 2026-11-20). Not built: an exhaustive analysis of a near
  neighbour's own records, specimen panels, taxonomy-derived near-neighbour suggestions.
- Report: the user's comments on the first HSV-1 record and the advisor's second review taken up
  (2026-11-20; [report](components/report.md)). The HSV-1 record of 16:52Z: 22 pages, nothing
  cut off, but a three-page sign-off. Since then specificity gaps are short lines, the site maps
  are in Part B and oligos are listed forward, probe, reverse
  ([decision](decisions/2026-11-20-sign-off-two-pages-amplicon-order.md)). Confirmed on the
  user's HSV-1 run of 2026-11-25: sign-off 2 pages, record 22
  ([run](runs/hsv1-2026-11-25.md)). The findings have since been condensed (no repeated list,
  specificity as one table per tier, shorter QC messages;
  [decision](decisions/2026-11-25-findings-condensed.md)). The user's run of 08:21Z confirmed
  19 pages, with a 2-page sign-off. Three small faults found in it are fixed (the closest site
  can now only be a site at warning or critical level, no repeated information lines, words
  instead of raw labels), confirmed by the user's run of 09:18Z. HSV-2 and VZV are not yet
  rerun on this code. The third report review is built, except M3
  ([decision](decisions/2026-11-25-report-round3-built.md)): rerun HSV-1 to see the figures and
  count its pages. First record with them (2026-11-25 17:00Z): 15 pages. The figures were then
  made larger at the user's request (2026-11-26), and the map now places each organism at its
  highest-level site. Since 2026-11-26 a run can carry the oligo design over from an earlier
  record (`--skip-oligo-design`; GUI option "Evaluate oligo design";
  [decision](decisions/2026-11-26-oligo-design-carried-over.md)).
- VZV rerun with near neighbours and the release axis: failed twice on 2026-11-19 (NCBI returned
  an HTML page without a request ID); the user retries later.

- Giardia lamblia: decide what the predicted detection of G. microti and G. psittaci means for
  the laboratory, and whether to put this assay on `status_axis: release` (two thirds of the
  records have no collection year) ([run](runs/giardia-2026-10-09.md)). The oligos still want
  confirming against Verweij 2004: they were supplied, not read out of the paper.

- Influenza A (matrix): rerun 2026-11-18 08:15Z ([run](runs/influenza-a-2026-11-18b.md)): inclusivity
  No flags, but Exceeds limit on a predicted 141 bp product in ON845595.1. Decide what to do with
  that record once NCBI answers: its sequence is influenza A filed under influenza B (M1
  translation 99.2% identical to influenza A M1, 25.0% to influenza B M1), reported to NCBI on
  2026-11-18 ([open item](open/on845595-mislabelled.md)).

# Working setup

- The user runs the tool on a Synology NAS: `scripts/run_assay.sh` (mounts `src/`, no rebuild)
  and the browser interface with Docker compose (`.env` with NCBI_EMAIL, NCBI_API_KEY, QAC_UID,
  QAC_GID, QAC_PORT=8880); the GUI container runs the image's code, so every update needs
  `docker compose build`.
- The GUI's configuration (its work folder's `config.yaml`) sets `inclusivity.status_axis:
  collection`; HSV-1, HSV-2 and VZV override it in their own assay files (the user set it in the
  GUI's copies on 2026-11-19). A record with `ncbi.resubmit_after_minutes: 0` comes from a run
  with the GUI's "Submit unfinished BLAST searches anew" box ticked (`--resubmit`), as the HSV-2
  runs at 09:19Z and 10:04Z; operational only, outside the inputs hash.
- This environment cannot reach NCBI's API hosts or the GitHub wiki; the user runs live checks
  (`scripts/smoke_test.py`) and publishes `docs/wiki/`.
- Carried over from the old progress log: the note that the smoke test was not re-run since 0.2.1
  is outdated (the user ran it with `--quick --expect-sweep` on 2026-09-30); a full smoke run
  before the next release is still worthwhile. Git tags v0.1.0 to v2.1.0 exist on the remote.

[^changelog]: CHANGELOG.md
[^sessions]: Session logs
[^open]: Open items
