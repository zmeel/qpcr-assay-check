# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/). Every release is tagged `vX.Y.Z`.

From v2.2.0 on, each release entry names its **code fingerprint**: the SHA-256 over every file of
the installed package (code, report templates, default limits) that every evaluation record
carries. `qpcr-assay-check fingerprint` prints the fingerprint of an installation; when it equals
a release's, that installation is the release, unchanged, wherever it runs.

## [Unreleased]

### Fixed
- **The record now says what a search left out.** The "Searches" table names, per tier, the
  taxa it was searched without, and lists each `off_target_exclude` entry with its reason.
  Before, the reason reached only the command-line output: the rotavirus A run of 2026-12-29
  left 10913 out without saying so.
- **Part A, from the second design review** (2026-12-24, points 2, 4, 5 and 6).
  - **Shorter rows:** the Target detection and Coverage rows are shorter (the rest of the
    coverage count is one number, detailed in Part B). In print, Scope and Result are wider.
  - **Example amplicon:** the off-target status cell and the sign-off line name an amplicon of
    the species the probe detects most, with that species' count.
  - **Figures:** both Part A figures have a heading and a one-line caption. An unnamed species
    ("Campylobacter sp.", also "uncultured") reads "species not named".
  - **Off-target table:** one line per species.
  - **Fonts:** the lead sentence and the findings list use the same face as the rest of
    Part A.
- **Report errors found by a design review** (2026-12-24, Campylobacter spp. record).
  - **Rationale status:** the first line of the inclusivity Rationale said "Status: No flags"
    under an Incomplete section; it now names the final status and how many are still to
    assess.
  - **Rounding:** a share short of all printed as "100.0%" (165,284 of 165,355); now ">99.9%".
  - **Copy counts:** the coverage table counts copies found, whole or cut by a contig end
    (1,963); the copies table counts whole copies assessed (1,925). The labels now say so.
  - **Cut-off label:** the Part A coverage figure cut off its longest label.
  - **Separators:** counts in the template and in the inclusivity sentences have thousands
    separators.
- **Colour and print** (same review).
  - **Status-window bar:** neutral grey instead of the "at risk" pattern.
  - **No detectable copy and escapes:** a neutral grey, not the "at risk" pattern.
  - **Detectable chips:** "detectable", "perfect" and "tolerated" are blue, as in the figures.
  - **Contrast:** chip text at 4.5:1 or more (it was 4.4:1).
  - **Print:**
    - backgrounds print without the browser's background option (`print-color-adjust`);
    - tier names stay whole;
    - a heading no longer stands alone at a page foot;
    - the run ID and hash print at text size.
- **Thousands separators** in the inclusivity lines "N of M listed assemblies not assessed yet"
  and "… could not be downloaded" (Campylobacter spp., 2026-12-09: "66535 of 166584").

### Added
- **`off_target_exclude` in the assay file** (user, 2026-12-29: "Build code exclusion").
  - **What it does:** lists taxa left out of every off-target search, each with a reason. A
    tier taxon that contains one is searched with `NOT` it. The report's "Searches" table shows
    what each tier was searched without, and lists every entry with its reason.
  - **Safeguards:** a taxon listed both here and in a tier is refused. One inside no searched
    taxon gets a "no effect" note.
  - **Why:** for records NCBI files under the wrong taxon. In the rotavirus A run, "Porcine
    rotavirus" (10913), filed under rotavirus C, held rotavirus A records and gave 29 false
    off-target amplicons. The rotavirus A file now leaves it out.
- **Part A per species** (design review, 2026-12-24, step A; decision
  `docs/knowledge/decisions/2026-12-24-part-a-per-species.md`).
  - **Detection per species:** one bar per species for every genome with the whole region,
    shown when there are two species or more. Workbook sheet "Detection per species".
  - **Off-target amplicons per species:** a table of the species with an amplicon (primer
    sites, amplicons, detected by the probe), the probe's detections first, at most 5 rows.
  - **Year figure:** Part A's year figure puts the years before the status window into one
    bar.
- **Example assay: rotavirus A, NSP3** (`docs/examples/rotavirus_a_nsp3.yaml`; the laboratory's
  oligo table, an LUMC assay, supplied by the user 2026-12-29; not checked against a
  publication).
  - **Oligos:** two forward primers, one reverse primer and a NED/BHQ2 probe, 84 bp at the 3'
    end of segment 7.
  - **References:** two NCBI references, one per forward primer, each exact for its primer,
    the reverse primer and the probe.
  - **Searches:** near neighbours are the ten other named rotavirus species. The variant
    analysis reads 4,866 segment-7 records in one run.
- **Example assay: N. gonorrhoeae RPA-LUNAS** (`docs/examples/neisseria_gonorrhoeae_rpa_lunas.yaml`;
  supplied by the user 2026-12-11; not checked against a publication). The oligos are exact in
  the supplied 211-nt reference (based on CP145052.1, WHO_F_2024).
  - **Use:** a sequence check only, not a PCR evaluation (the user). A1' is the target site of
    a Cas9 sgRNA, entered as the probe. The header says where the mismatches are in the record
    and which TaqMan classes and limits to ignore.
- **Example assay: the laboratory's Campylobacter duplex** (LDT, supplied by the user
  2026-12-07; not checked against a publication). Three files:
  - `docs/examples/campylobacter_spp_duplex.yaml`: *Campylobacter* spp., VIC/MGB, target the
    genus;
  - `docs/examples/campylobacter_jejuni_duplex.yaml`: *C. jejuni*, FAM/TAMRA, with *C. coli*,
    *C. upsaliensis*, *C. helveticus* and *C. lari* as near neighbours;
  - `docs/examples/campylobacter_duplex_mix.yaml`: all six oligos, for `--qc-only`.

  One file per target, because a file is judged against one target and the variant analysis
  reads only its first region. All oligos are exact in their supplied references; no live run
  yet.

### Changed
- **Species view only when the names are species** (user, 2026-12-29: "Apply all three").
  - **Rule:** Part A's "Target detection per species" and the workbook sheet "Detection per
    species" appear only when at least 90% of the genomes carry a binomial species name.
  - **Why:** the rotavirus A records ("Human rotavirus", "Porcine rotavirus", "Rotavirus A")
    showed hosts and strains of one species as species of their own.
- **Rotavirus A file, after its first run:**
  - status by release year (the laboratory's config uses collection years, which gave only
    95 records);
  - `max_sites_per_query` 6,000;
  - at most 4 taxa per BLAST search, because the organism list's hit list was full.
- **Sign-off back on two A4 pages** (user, 2026-12-24: "Move both to Part B").
  - **Year figure:** Part A no longer shows target detection per year; Part B keeps both year
    axes.
  - **Needs attention:** the rows are one line in Part A, with a link to the table in Part B.
    This reverses the 2026-11-27 decision to show the first two rows in Part A.
  - **Print check:** the Campylobacter spp. record of 2026-12-24 goes from 3 sign-off pages to 2.
- **The Docker image installs locked package versions** (`requirements.lock`, made by
  `scripts/lock_requirements.sh` with uv in the Dockerfile's Python image): every package at an
  exact version, installed with `--require-hashes`, then the tool with `--no-deps` and a
  `pip check`. Before, each build took the newest versions `pyproject.toml` allows. The analysis
  code and its fingerprint do not change; `pip install` outside Docker is unchanged.
- **Site maps scale to the largest share** (user, 2026-12-12: on the fixed 0-100% scale, 2 of
  4,285 genomes did not show). All oligo maps of a record share one axis, topped at the
  largest share rounded up (0.01% ... 100%), and the top is printed on the axis.
- **The report for assays with long oligos** (S. aureus, 2026-11-30).
  - **Variant tables:** the whole-fragment alignments get a smaller print font when the three
    sites together exceed 72 bases (never below 5.4 pt). At 26 + 31 + 32 nt the tables were
    wider than A4, so the browser printed the whole record about 10% smaller.
  - **Status table columns:** in print, Scope and Result keep 16% of the width each and the
    figure column 26%.
- **Cuts at max_sites_per_query make one line per tier:** the count goes with the oligo,
  e.g. "Only the strongest alignments checked for Martineau2 (2,547) and Martineau (4,000)",
  instead of one sign-off line per oligo.

## [2.3.0] - 2026-11-27

The off-target search tiers and the report after the advisor's two reviews of 2026-11-20
(docs/reviews) and four rounds of the user's comments on real records. Every searched tier is
assessed, a tier left out needs a reason, tier taxa are checked against the target's lineage,
searches are balanced and near neighbours are read cautiously. The report comes in three parts
printable on A4: a two-page sign-off, the evidence, and Part C as numbered tables; the
Needs-attention table has a cut-off, and oligo design can be carried over from an earlier run.
The HSV-1, HSV-2 and VZV examples name their near neighbours and judge inclusivity by release
year; a Staphylococcus aureus example is added. **Specificity results change against 2.2.0**:
tiers are searched differently (balanced searches, a taxon in two tiers once, NOT the target
where a tier contains it), so most searches are new BLAST submissions, and near neighbours are
read cautiously. Rerun an assay before comparing it with an older record.

Code fingerprint (`qpcr-assay-check fingerprint`):
`a5386bff54b1ff767d2251366fb27abb458dfc8117d62ad09f62a2565f64f103`

### Added
- **Example assay: Staphylococcus aureus, realT Martineau** (`docs/examples/staphylococcus_aureus_martineau.yaml`):
  the laboratory's real-time adaptation of the Sa442 PCR of Martineau et al. 1998, two alternative
  FAM/TAMRA probes, five tier groups with the *S. aureus* complex as near neighbours. Primers
  checked against the paper; not yet run live.
- **A cut-off for the Needs-attention table** (user and advisor, 2026-11-27, on the influenza A
  record: 272 combinations, 30 listed, most under 0.1%).
  - **Rule:** a combination that is not detectable gets its own row when it is one of the 3
    most frequent of its outcome, or in at least 2 records and at or above 0.1% of the records
    with all three sites (likely failure: 0.01%). At most 20 rows. Before, every combination
    was listed up to 30 rows.
  - **Folded rows:** one per outcome. Each gives the records left out, the largest of them, the
    rows over the cap, and where they fail per oligo.
  - **Site variants seen only in folded combinations:** the same bar. Tolerated variants are
    left off the Needs-attention lines.
  - **Workbook:** sheet "Fragment variants" has a new column "Listed in the report", which says
    whether each combination is listed and why.
  - **Setting:** `report.needs_attention`, lab-wide and display only. It is shown in Part C
    under "Limits applied".
- **Oligo design can be carried over** (user, 2026-11-26: "After the first run oligo design is
  known and therefore not to be repeated in each run").
  - **How:** `run --skip-oligo-design`, or the **Evaluate oligo design** option in the GUI.
  - **What happens:** the oligo design is taken from the newest earlier record of the assay
    with the same oligos, reference amplicons, reaction conditions and oligo limits.
    `RunResult.oligo_design_hash` fingerprints these; `oligo_design_from` names the source
    record.
  - **Status:** it still counts, so HSV-1 keeps "Exceeds limit" for its primer Tm.
  - **Report:** Part A names the source record, and Part B shows a notice instead of the QC
    tables. The workbook and results.json keep every check.
  - **Fallback:** with no matching record, oligo design is evaluated as usual.
  - **Not allowed with `--qc-only`.**
- **A report in three parts, printable on A4** (advisor's report review of 2026-11-20, taken up
  in full by the user): a two-page sign-off (status sentence, the required statements in one
  line, "What was checked" with a small figure per row, target detection per year as stacked
  bars with the status window bracketed, per-oligo mismatch maps, the first "Needs attention"
  rows in their coloured layout, the findings that need a decision, the decision box); the
  evidence in the order of the summary rows; an appendix with the rules text, methods,
  configuration and limitations. Figures are inline SVG (`report/charts.py`), colour plus
  texture per class so they read in greyscale; every number in a figure is also in a table or
  the workbook (new sheet "Mismatch positions").
- **After the first real record in that layout** (the user's comments and the advisor's second
  review, 2026-11-20): a "Part A · Sign-off" label; the oligo QC as a matrix (a row per check, a
  column per oligo, the limit once; messages and hairpin drawings only where flagged); in Part C
  "Limits applied" and "Settings that differ from the defaults" (with their source), the full
  configuration in a new workbook sheet "Configuration"; hits per query in a new sheet "Hits per
  query", Part C keeping the incomplete ones; the sign-off lists findings that exceed a limit or
  leave evidence missing in full and one line per check that needs review, the full list opening
  Part B. **"Variants per oligo" merged into the whole-fragment table** (user): every site that
  is not perfect shows its rule and its changes ("-21 C-A, -18 S=C"), a folded row names the
  site variants that no listed row shows, and the per-oligo totals stand beside the mismatch
  maps; the sheet "Oligo variants" gained "Changes" and "Rule".
- **`specificity.tier_waivers`** (tier: reason): a required tier deliberately done without, e.g.
  near neighbours when the closest relatives are in the organism list. The report prints the
  reason, and the tier does not make the run Incomplete.
- **`specificity.probe_scan_max_products`** (1,000): products fetched to re-align the probes in,
  a budget of their own (review F3).
- **`specificity.cautious_tiers`** (default `[near_neighbours]`): there a site graded at risk or
  indeterminate primes or binds at warning level, a gapped probe site included, whatever
  `probe_binds_if` says: the R1-R9 classes rest on near-identical sequences, as near neighbours
  are (review F8).
- **"Not detected (bounded)"**: where products remain without a re-aligned probe, or a tier's
  product list was cut at `max_amplicons`, the code checks whether every probe site that could
  bind (up to 2 mismatches, 1 for an MGB probe, no gap) is always reported by that tier's
  searches, no list was cut, the probe passes the relevance filter with those mismatches, a
  gapped probe site cannot bind in the tier and, for a cut list, no binding probe site lies on a
  record beyond the cut. Then the finding is information instead of Incomplete; otherwise it says
  which condition fails (review F3, F4).
- Product findings count **distinct product patterns** by the sequences under the oligos (F4);
  the reporting floor is given **per search** as well as per tier (F6).

### Changed
- **Every text and table at the page width on screen** (user, 2026-11-27: "All text
  fields/tables should be page wide"). Paragraphs were capped at 46rem, the statement box at
  60rem, the decision box at 52rem, and the year panels at 600px each.
  - The two year panels now share the width.
  - The count beside a year bar is no longer cut off: the figure grows to fit its longest line.
  - In print, Part C is set a little tighter, so the influenza A record ends on page 14 instead
    of putting its footer alone on page 15.
- **Thousands separators in the year texts of Part B** (influenza A, 2026-11-27 10:50Z):
  "73362 judged" and "12254 collected before 2017" now read 73,362 and 12,254, as elsewhere.
- **Part C rebuilt** (advisor, 2026-11-27; user: "Yes build all"; decision
  `docs/knowledge/decisions/2026-11-27-part-c-rebuilt.md`).
  - **Structure:** seven numbered blocks, C1 terms, C2 mismatch classes, C3 what the search
    could and could not find, C4 methods, C5 limits and settings, C6 other limitations, C7
    required statements. Mostly tables at the full width (on screen the text was capped at
    46rem), with each point once.
  - **C2:** a classes table and a rules table with each source next to its rule.
  - **C4:** the BLAST row is split into what NCBI received and the tool's own settings, and the
    taxon check is a table with the RIDs.
  - **Corrections to the text:**
    - a single MGB mismatch is indeterminate only outside the 3′-most 7 nt;
    - how a gap counts;
    - "expert judgement" where a probe rule has no published basis;
    - "read from the figure";
    - R8 written "≥3 + ≥2, or ≥4 + ≥1";
    - what is not modelled for modified probes;
    - four cross-references that led nowhere;
    - `tier_waivers` printed "none";
    - the variant search's own BLAST parameters (word size 11, expect 10, hit list at least
      500) in the Methods.
  - **No rule, limit or number changed.**
- **Part A layout** (influenza A, 2026-11-26: a 4-page sign-off).
  - The status table may break between rows.
  - With more than 3 oligo-design checks, the status cell only counts them; the sign-off list
    names them.
  - Strain names are grouped per organism, for example "Influenza A virus 6 (6 strain
    names)"; the workbook keeps the full names.
  - The inclusivity shares print the count below 1%: "0.025% (18) likely failure", not
    "0.0%".
  - Thousands separators in the per-oligo totals.
  - The variant table fits an A4 page (influenza A, 2026-11-27): it was 26 px too wide, so the
    browser printed the whole record 3.6% smaller. The outcome chip may wrap, the alignments
    are set at 6.5 pt, and the organism column keeps whole words ("Influen za" before).
  - Strain names written without a space before the bracket, or as "Influenza A Virus", are
    grouped with the rest.
  - Part A shows the first 2 Needs-attention rows (was 3); all listed rows stay in Part B.
  - In the variant tables the class labels print at the table's size and break only between
    words ("likel y fail ure" before); a share is kept whole; strain counts have thousands
    separators.
  - Shorter sign-off lines:
    - an off-target amplicon finding reads "Specificity, Clinical organism list: 1 amplicon
      detected by the probe (141 bp on ON845595.1, Influenza B virus)"; the full message opens
      Part B;
    - the oligo-design line names each check once with its oligos: "Tm (infa_fwd); longest
      single-base run (infa_probe1, infa_probe2)".
- **Shares below 1% print with two significant digits** (0.087%, not 0.1%), so a row and the
  0.1% bar compare in the same terms.
- **One rule for "closest site"** (code review, 2026-11-26). Each table and figure applies the
  same rule: the highest level first, then the fewest mismatches and gaps, then the longest
  clean 3′ end (`specificity/closest.py`). This covers the off-target tier table, Part A's dot,
  the off-target map, the per-species table (charts off) and the findings' "closest:" text.
  Before, the per-species table could name a different site than the map.
- **Part A's and Part B's year figures share one builder.** Part A now also shows a "date not
  read" bar. Its caption no longer points to a table that is only printed when charts are off.
- **Dead code removed** (code review, 2026-11-26), about 300 lines:
  - **Templates:** the leftover `panel.html.j2`, an empty chart loop, CSS rules that matched
    nothing and an unreachable template branch.
  - **Report code:** seven values passed to the template but never used, the per-oligo
    variant view the merged table replaced, the old Part A glyph, an unused legend strip and
    the unused "compact" year-figure option.
  - **Functions** nothing called: `detectable_percent`, `is_mgb`, `load_outcome`,
    `category_of`, `STATES` and `_SITE_KINDS`.
  - **Repeated calculations:** several values in `render_report` are now computed once.
  - **Tier names** come from one function everywhere.

  Kept on purpose: the tables shown when charts are off, the branches for records made before a
  field existed, and every results.json field.
- **Year figures side by side, in time order** (user, 2026-11-26, on HSV-2):
  - **Size and placement:** each is 600 px wide, so release and collection year sit side by
    side on screen; in print they stay one under the other, so they remain legible on A4.
  - **Order of the collection-year figure:** "no usable date", then "before <year>", then the
    years.
  - **Same wording in every row:** an off-target row without primer sites now also reads
    "0 critical / 0 warning primer sites without amplicon".
- **Larger, clearer figures** (user, 2026-11-26, on the first HSV-1 record with them: "The goal
  is to give meaningful explanations, not fewer pages").
  - **Year figures:** release year and collection year are now full width, one under the
    other. "before 2017" and "no usable date" come first and are no longer drawn pale as
    "few".
  - **Off-target site map:** larger, with a number beside each mark and a table below giving
    organism, tier, closest primer site, mismatches, gaps, clean 3′ end and level. The names
    used to run into each other.
  - **Each organism's closest site is its highest-level one** (critical, then warning, then
    the fewest mismatches). By mismatches alone, a minor site with no clean 3′ end stood for
    *T. pallidum*, which has 577 warning sites.
  - **Hairpin and dimer strip:** larger.
  - **Small fixes:** oligo names no longer break in the closest-sites table, and the probe line
    names tiers in plain words.
- **Third report review, built** (user, 2026-11-25: everything except M3, the combination
  chart).
  - **Print:** long tables break between rows and repeat their header; headings stay with
    their content.
  - **Sign-off:**
    - One count basis for primer sites.
    - Incomplete rows name their gap; rows without an amplicon name their closest primer site.
    - Exceeds-limit lines name the limit.
    - The Tm figure marks the worst variant and names its bands.
    - The coverage figure draws the status window apart.
    - Plain inclusivity shares, and tier names instead of keys.
  - **Cuts:**
    - "What the searches could report" is one sentence plus exceptions (sheet "Hits per
      query" keeps every row).
    - The second Tm figure, the duplicate Amplicon table, the YAML copy of the assay settings
      and the off-target heading chips are dropped.
    - The Rationale shows only when the status is not No flags.
    - The incomplete queries are one line, and Limits applied is one row per group.
  - **New figures:**
    - Year panels by release and by collection year, replacing the per-year tables.
    - An off-target site-level map (each organism once, at its closest primer site, filled
      with its level), replacing the per-species table, with a matching dot in Part A's
      off-target rows.
    - A hairpin and dimer strip; only flagged structures keep their drawing.
    - A coverage accounting figure, with zero-count coverage rows folded into one line.
  - **Without charts**, the tables remain. On the sample record: 13 pages to 11, sign-off 2.
- **The tier table counts primer sites without an amplicon** (user, 2026-11-25). The column
  "critical, in an amplicon" is gone: it was roughly twice the amplicon count. The other two site
  columns are now one, "Primer sites without amplicon: critical / warning". These are the leads
  the check for the opposite primer follows. Warning sites are now split by amplicon too, as
  critical sites were (findings `primer_warning_product` and `primer_warning_no_product`), so a
  site in an amplicon is counted once, by the amplicons.
- **Shorter Review lines on the sign-off** (user, 2026-11-25, after HSV-1 with
  `max_amplicons: 1000`). An off-target tier now reads, for example, "Specificity, Near
  neighbours: 634 amplicons, none detected by the probe", where it used to name one example
  amplicon. The "(details in Part B)" suffix is gone: the line under the list already points to
  Part B. The findings list prints a little more compactly. With six findings, the sign-off is 2
  A4 pages again.
- **Plain words** (user, 2026-11-25):
  - **Amplicon, not product.** The report, the findings, the workbook (sheet "Predicted
    amplicons"), the GUI and the user guide now say "amplicon" instead of "product".
  - **"Check for the opposite primer", not "partner scan".**
  - **Each gap says what stopped, at which setting, and what that leaves unknown.** For example:
    "Amplicon list stopped at 500 (max_amplicons); amplicons beyond it are not checked and
    cannot be ruled out as detected".
  - **Plain-language notes.** Each gap's full note explains it and says how to close it.
    "Bounded" and "not bounded" are gone: "Not detected (bounded)" now reads "(proven)".
  - **Unchanged:** the setting names, the results.json fields and the log lines. Records made
    before this change keep their old wording.
- **Findings condensed** (user, 2026-11-25). "All findings behind the summary" is gone: every
  line in it was printed again elsewhere in Part B. The full list stays in the workbook sheet
  "Findings" and in results.json, and Part A points there. Lines that no Part B section shows,
  such as unsearched tiers or a missing human background, are listed under "Other findings".
- **Specificity findings as one table**, with a row per tier. The columns are products (detected
  / amplified, with distinct patterns), primer sites (critical in a product, critical with no
  product, warning), probe sites, the closest primer site, the evidence missing and the status.
  Each count is shown in the colour of its finding. Each gap is a short line in the table; its
  full message is a numbered note below it. Findings that fit no column are listed under "Other
  specificity findings". This table replaces the per-tier notes and the "Findings" list. Records
  made before this change keep the old list. Specificity findings gained `kind`, `count` and
  `site` for this; the not-searched and fetch-failure gaps gained a short wording.
- **Fixes after the first condensed HSV-1 record** (user, 2026-11-25):
  - The closest primer site is now chosen among sites at warning or critical level, in the tier
    table and in Part A's glyph. Before, a minor site could be shown, such as 2 mismatches but
    only 2 clean 3′ nt. Such a site cannot prime, and the row's counts leave it out.
    Part A's glyph and the table now always show the same site: on a tie the one with the
    lower site id is picked, where before the glyph and the table could each pick a different
    one.
  - The partner-scan summary and the count of primer sites forming no product are no longer
    repeated under "Other specificity findings". They are already in the products paragraph,
    which is now also printed when no product is predicted.
  - The product and site tables name the tier ("Near neighbours") and the probe signal in words
    ("amplified, not detected").
- **QC messages only where they add something**: a message that only restates the cell ("…is
  outside the preferred range…") is no longer printed under the QC matrix or the pair and
  amplicon table. Messages such as the 3′-end G/C warning and the reference-amplicon mismatch
  remain.
- **The sign-off fits on two A4 pages, decision box included** (user, on the HSV-1 record of
  2026-11-20). Specificity gaps are one short line per tier and kind, e.g. "Specificity,
  Background: relevant alignments cut at max_sites_per_query (FP_v8, P)", with the full
  messages in Part B. Specificity findings gained `short`, `tier` and `about` for this. An oligo
  check beyond its limit names the oligo. The per-oligo mismatch maps open Part B's target
  detection, and Part A keeps their totals with a link. The decision box stays on one page with
  its heading and note, and the NCBI line moved into the header.
- **Oligos in their order on the amplicon** (user): the report and the workbook list oligos
  forward, probe, reverse, as the whole-fragment table does. Before, the site maps, Tm figure, QC
  matrix and assay table put the probe last. The searches keep their order (`Assay.oligo_list`);
  the report uses the new `Assay.amplicon_list`.
- **Every searched tier is assessed** (review F1). A tier left out of
  `specificity.off_target_tiers` used to be searched but not assessed, and its summary row read
  No flags, even with a product the probe detects. `off_target_tiers` now only names the tiers a
  run must search for No flags; its names (and those of `tier_waivers`, `cautious_tiers`) are
  checked, and `target` is refused.
- **A configured tier that was not searched, and an organism name that did not resolve, are
  Incomplete above Review** (review F7): they only kept No flags away; next to a Review elsewhere
  the gap showed only as a "Not assessed" row.
- **Tier taxa are checked against the target's lineage and against each other** before a search
  (review F2, `search/tiers.py`): the target itself or a taxon inside it outside `target.taxa` is
  refused (an organism-list entry for a species of a genus target counted its genomes as targets
  and as off-target products); a taxon that contains the target is searched with NOT the target
  (an "Influenza A virus" entry for a subtype assay searched the target's own records); a taxon
  listed in two tiers is searched once, in the more specific tier (human was searched twice with
  the packaged list); descendants searched by a more specific tier are left out of a wider search.
  A record of the target is set aside in any off-target tier.
- **A tier's taxa are split into balanced searches** (review F6): 23 taxa as 12 + 11, not 20 + 3,
  whose 3-taxon tail search set the whole HSV-2 exclusivity floor.
- **`specificity.eukaryote_taxids`** is matched against the organism's NCBI lineage and defaults
  to `[9606, 2759]` (2759 = Eukaryota in NCBI Taxonomy, confirmed by the user 2026-11-20): a
  product of an RNA assay on a Candida or Trichomonas genomic record got no genomic-DNA note
  (review F9).
- **HSV-1, HSV-2 and VZV examples: status by release year** (`inclusivity.status_axis: release`;
  user, 2026-11-18 and 2026-11-19): in the HSV-1 run of 2026-11-17, 63.7% of its records had no
  collection year and one was collected 2023-2026; in the HSV-2 run of 2026-11-19, 46.5% had none
  and 6 genomes were collected 2023-2026; in the VZV run of 2026-11-17, 75 records were collected
  2023-2026, below the 100 a status needs. A status by collection year could not be reached.
- **HSV-1, HSV-2 and VZV examples: the closest relatives are near neighbours** (user,
  2026-11-19): each panel's first group (HSV-2 or HSV-1 and the macaque B virus; for VZV also
  simian varicella virus) moved from `exclusivity_organisms` to `near_neighbour_taxids`, so the
  configured near-neighbour tier is searched instead of reading Not assessed. The report shows
  them first and always, and they are read cautiously (`cautious_tiers`, above).

### Fixed
- **Two workbook sheets were both named "Findings"** (code review, 2026-11-26). The second was
  silently renamed "Findings1", so the report's pointer to sheet "Findings" led to the
  specificity findings only. The specificity sheet is now "Specificity findings"; "Findings"
  holds every finding of the run.
- **A carried-over oligo design named no commit**: the source commit was read from a key that
  does not exist (`commit` instead of `git_commit`).
- **GUI: a jump within the report stays in the report** (user, 2026-11-25). The GUI adds
  `<base target="_blank">` to the report so that NCBI links open in a new tab, but this also sent
  the jumps in the "What was checked" table (to `#specificity` and so on) to a new tab. That tab,
  opened from the sandboxed frame, does not carry the GUI login, so it showed the login page.
  Links within the report now get `target="_self"` when the GUI serves it. The file on disk is
  unchanged.
- **Wide tables were cut off at the page edge in print** (second report review): seven tables of
  the HSV-1 record were wider than A4, and the reverse primer's 3' end did not print; they wrap
  now. "Hit list full" meant two things in two tables: now "List reached its size limit" and
  "Relevant hits possibly cut". Methods printed Python notation for the BLAST parameters and RIDs.
- **The printed report left out every folded section** (report review): the print rule meant to
  open closed `<details>` had no effect in current browsers, so a printed record lacked the oligo
  QC tables (the evidence of HSV-1's Exceeds limit), the findings and the configuration. Nothing
  of the record is folded now.
- **Shorter prose** (report review): the mismatch classes, the primer-pair rule and the window
  rules once, in the appendix; distinct site patterns once; the score floor as a table; organisms
  without a site on one line and sites named by their mismatches instead of internal IDs; closest
  off-target sites that bind the same way merged; per oligo the records by class instead of
  "Perfect in 0 of 614"; the per-oligo tables per year in the workbook only. The page-1 line no
  longer counts an Exceeds-limit row as "flagged for review". A QC message on a degenerate oligo
  names its worst variant and the range (it named the first, between the range and the chart's
  midpoint).
- **The exclusivity table groups hits by NCBI lineage** (review F5): a row resolved to a genus
  ("Parechovirus") collected none of its species' hits; a hit now belongs to the most specific
  row among its organism's ancestors. A row searched once in another tier says so and shows that
  tier's evidence. The taxon restriction check counts the relevant hits by lineage (inside, set
  aside, not checkable) instead of exact IDs, which read 0 of 1,649 for HSV-1.
- **Probe re-alignment inside products was starved** by the partner scan, which shared its fetch
  budget and went first: in the HSV-1 run of 2026-11-19 none of the 500 HSV-2 products was
  searched for an unreported probe site (review F3).
- **A partial BLAST hit that can only stay "minor" is re-aligned after all when the graded
  classes decide** (live influenza run, 2026-11-18): the filter that skipped such a fetch was
  written for the count-based levels, but since 2.2.0 a "minor" site graded tolerated (one
  mismatch at -3, R1) primes. On an influenza B record the forward primer bound perfectly while
  its reverse site, with 3 bases unaligned at the 3' end, was never graded, so the product was
  not predicted. `specificity.sites.worth_realigning` now rules a hit out only by the mismatch
  bound; more windows are fetched per run (cached).
- **The report's sentence on predicted products** still said a product needs two primer sites
  "of at least warning level"; since 2.2.0 a site's graded class decides too, and the sentence
  says so (records made before 2.2.0 keep the old wording).

## [2.2.0] - 2026-11-17

The analysis after two code reviews and an independent whole-project evaluation (2026-11-17).
Every record now names the code that made it (a code fingerprint and the git commit), and
missing evidence no longer reads as No flags. Off-target sites are graded by the same rules as
the target (R1-R9) together with the old mismatch levels; possible deletions count in the
inclusivity status, which ends at the run's year; R6 grades ambiguity codes over a primer's
3'-most 16 nt and the whole probe, and MGB probes are recognised from their dye names. Also:
the variant analysis counts only the records NCBI lists now and remembers its lookups, BLAST
resubmission is bounded, the knowledge bundle, upload of assay files and progress bars in the
GUI. **Off-target and inclusivity results change against 2.1.0: rerun an assay before comparing
it with an older record.**

Code fingerprint (`qpcr-assay-check fingerprint`):
`b68fa8fe6c8946a15c1bc1bc7a49362b868c1484327fbb56ad9c3d9348e44455`

### Added
- **`qpcr-assay-check fingerprint`**: version, code fingerprint and commit of the installed code,
  to compare with the fingerprint a release lists here.
- **`scripts/build_gui.sh`**: builds the GUI image with the commit it comes from (Docker build
  arguments `QAC_GIT_COMMIT`, `QAC_GIT_DIRTY`), so GUI records name the commit too, then
  restarts the GUI and prints the fingerprint. A plain `docker compose build` still works; its
  records say "commit not known".

- **Upload an assay file in the GUI** (user, 2026-10-23: "make a button on the web page to
  upload a (new) assay.yaml"). The Assays page has an Upload form next to "Create from the
  template": the file is saved under the name typed in or else its own, and opened in the
  editor. It must be UTF-8 YAML text of at most 1 MB; an upload with the name of an existing
  assay is refused rather than overwriting it (user decision).
- **Knowledge viewer** (user, 2026-10-04: "Make the viewer"): `python scripts/knowledge_viewer.py`
  writes `work/knowledge-viewer.html`, one self-contained file without external requests: a map
  of every concept and its links (colour and shape per folder, a ring for concepts verified by a
  person), a list with each concept's review state, search, and a reading panel with the rendered
  text, sources, links and what cites it.
- **Knowledge bundle** (user, 2026-10-04: "Build as you propose"): `docs/knowledge/`, the
  project's knowledge in the Open Knowledge Format v0.2 (markdown with YAML frontmatter): the
  grading rules, the papers and NCBI documents they rest on (citations checked in PubMed), the
  user's dated decisions, the example assays, key numbers of the live runs, NCBI facts, the code's
  components and the open items. Hand-written concepts start as `draft` and unverified; the
  settings, releases, indexes and `log.md` are generated by `scripts/build_knowledge.py` from the
  default configuration, CHANGELOG.md and PROGRESS.md. `tests/test_knowledge_bundle.py` checks
  OKF conformance, links, footnotes against `sources`, and that the generated parts are current.
- **Open review items 8, 6 and 9** (user, 2026-10-03):
  - **What the specificity search cannot find**, under "Reported down to": BLAST needs an
    unbroken run of the word size (7) of matching bases, so a site with only shorter runs is never
    found (Ye et al. 2012 estimate about 0.5% of 2-mismatch sites of a 20-mer), and the E-value
    cut-off is lower than Primer-BLAST's default of 30,000, so this search is less sensitive than
    Primer-BLAST with its defaults.
  - **An RNA note** for assays with `template_type: RNA`: the classes rest on Taq on DNA and the
    reverse-transcription step is not graded; Christopherson et al. 1997 measured 2-4 internal
    mismatches without significant effect and 5-6 cutting yield about 22- and 100-fold in RT-PCR.
  - **The status figure under the other homopolymer setting**: a rationale line and the summary
    row give the detectable share of the same judged genomes if single-base run-length
    differences were tolerated (or not); results.json `inclusivity.bulge_alternative`.
- **Why each escape fails** (user request 2026-10-02, after checking GCF_001025995.1 by hand in
  the Neisseria run: its 3 assembled copies all read A8/A9 at NG-R's poly-A 7): every escape now
  carries the failing site(s) of its best copy and a kind: *single-base run length only*
  (detectable if homopolymer bulges were tolerated), *a gap in a site's alignment*,
  *mismatches*, or *mismatches in both primers together* (rule R8). The report's escape row
  counts them per kind with examples; the workbook has a sheet "Escapes" with every escape, its
  kind, the failing sites, the assembly level and the number of copies; results.json has
  `escape_reasons` and `escape_rows`. Nothing about which genomes count as escapes changes.
- **Distinct site patterns** (theory reviews 2026-10-01, item 3; user go-ahead 2026-10-02):
  next to the genome count, the status window again with genomes whose three best-copy sites
  are identical (oligo and aligned genome bases) counted once: how many patterns, the share
  detectable, at risk and likely failure, how many genomes carry the failing patterns and the
  most common one. A clonal outbreak sequenced a thousand times weighs once here. Information
  only: the status still counts genomes. In the rationale, the summary row, the report under
  the whole-fragment table and results.json (`inclusivity.distinct`).
- **Status by collection year** (theory reviews 2026-10-01, item 4; user go-ahead 2026-10-02):
  new setting `inclusivity.status_axis: release | collection`, default `release` (unchanged
  results). With `collection`, the status window counts the year the sample was collected (the
  table by collection year), genomes without a usable collection date are left out of it and
  counted in a rationale line with their share, and the release-year figure is given as
  information. When more than `max_undetermined_percent` (25%) of the genomes with the region
  have no usable collection year, the status is Incomplete (user, 2026-10-02), as for
  undetermined genomes. The channel statuses are over all assessed genomes and do not change.

- **Why a cut genome has no judged site** (user request 2026-10-02, after the Legionella run
  with 4,441 genomes cut by a contig end): the report's coverage row, the workbook's coverage
  sheet and results.json (`coverage.cut_reasons`) break them down: the fragment itself not in
  the assembly (only the sequence beside it reaches a contig end), part of the fragment but no
  whole site, named sites cut off with the whole ones detectable or already failing, every site
  whole on the cut copies but not all detectable. Counts per reason, how many are complete or
  chromosome-level, examples. Information only: they stay undetermined.

### Changed
- **The rest of the whole-project review of 2026-11-17:**
  - P3, one rule set: off-target sites also get the R1-R9 classes
    (`specificity.graded_off_target`, on by default). A site graded likely failure never primes
    or binds, one graded perfect or tolerated always does, at risk and indeterminate ones need
    the old level. A critical primer site in a product is now Review
    (`primer_site_critical: WARN`); Exceeds limit comes from a product the probe detects.
    Off-target results change accordingly.
  - P6: a complete assembly without the region, or a record with the sequence on both sides but
    no copy of it, counts as likely failure in the whole-fragment status (possible deletions);
    more unavailable records than `max_undetermined_percent` keep the coverage Incomplete.
  - P7: the report's specificity limitations say what core_nt leaves out.
  - P8: the status window ends at the run's year even when no record was released in it.
  - P9: RNA assays say how many genomes fail through the reverse primer alone.
  - P10: a primer pair with 2 + 2 mismatches is flagged; the report no longer presents R8 as
    deciding outcomes.
  - Stale statements corrected in MISMATCH_CLASSES.md, the default configuration's comments,
    the README and the knowledge bundle; the HSV-1 run page says it predates these fixes.
- **Every record names the code that made it** (whole-project review of 2026-11-17, P1): the
  `tool` block of `results.json` and `search.json` carries a code fingerprint (SHA-256 over every
  file of the installed package: code, report templates, default limits) and the git commit with
  a local-changes flag when it can be read; the report header and Methods, the workbook and the
  GUI show them. `scripts/run_assay.sh` passes the checkout's commit into the container. The
  version string alone did not tell unreleased code from the release.
- **Missing evidence no longer reads as No flags** (P2): a configured off-target tier that no
  search of the run covered (e.g. near neighbours without taxa, or human background) holds a
  clean result at Incomplete and says how to resolve it; an organism-list name that did not
  resolve keeps the exclusivity section from passing.
- **R6 over the region the rules count** (P4): an ambiguity code in the genome is graded both
  ways over a primer's 3'-most 16 nt and anywhere in a probe, not only in the last 5 nt. A lone
  code beyond the last 5 nt now reads tolerated instead of perfect (detectable either way).
- **MGB in the dye names** (P5): a probe whose reporter or quencher names MGB (e.g. MGBNFQ) is
  graded as an MGB probe; an LNA probe is graded by the unmodified-probe rules and the record
  says so.
- **A progress bar for the re-alignment and the partner scan** in the GUI's run page (user,
  2026-10-23). Both loops now log their count about every 2% (the partner scan logged every 200
  primer sites, so a scan of 139 sites showed nothing until it ended, and sites skipped at the
  window limit were never counted); the run page reads those lines as it does the genome scan's,
  and a new stage clears the previous stage's count.
- **The intended target is no longer searched as a BLAST tier by default** (user, 2026-10-23,
  after an influenza run in which that search took 19 hours). New setting `search.target_tier`
  (default false). Since the exhaustive variant analysis replaced its hits (2026-09-29) the tier
  fed only one line, "Intended target: hits with a perfect full-length match per oligo", while for
  a large target it was the slowest search of a run (influenza A: 1.68 million records). The
  variant analysis assesses every record of the target and shows whether each oligo matches it.
  A full run with no off-target taxa configured now runs its variant analysis instead of stopping
  with "Nothing to search"; the `search` command and the GUI still refuse an empty plan, and say
  which settings to change. The smoke test keeps its positive control by switching the tier on.
- **An inclusivity Exceeds limit is held back to Incomplete while genomes or records are still to
  assess** (user, 2026-10-07: "Keep incomplete for now", after an influenza run read Exceeds
  limit at 76.9% on 45,000 of 172,768 records). The analysis works newest publication year first,
  so a partial run is weighted to the most recent year: in that run 2026 was fully assessed at
  86.1% detectable, half of 2025 at 75.2%, and 2024 and earlier not at all, and the figure had
  already moved 85.4% → 83.6% → 76.9% as coverage grew. The status is now Incomplete and the
  sentence names what the limit would have made it ("Status: Incomplete (Exceeds limit (below
  80%) on the genomes assessed so far, held back while genomes are still to assess …)"), so the
  reviewer sees the warning without a filed Exceeds limit. It applies per probe channel too,
  since the status is the worst of the whole-assay figure and the channels. New setting
  `inclusivity.limits_need_complete_coverage` (default true) files the Exceeds limit on the
  genomes assessed so far instead; a Review and a no-flags figure wait either way, as they have
  since the code review of 2026-09-27, because missing evidence is never "no flags".

- **An unmodified probe with 3 or more mismatches is a likely failure** (rule R9; user decision
  2026-10-07). Until now the unmodified branch had no ceiling: one mismatch outside the last 5 nt
  was tolerated and *everything else* was at risk, so the Legionella run of 2026-10-02 graded an
  11-mismatch, 2-gap site of the 35-nt LEGpneu probe at risk while the 19-nt MGB LEGgenus probe
  with 7 mismatches on the same genome was a likely failure. Now: 1 outside the last 5 tolerated,
  1 in the last 5 or 2 anywhere at risk (Klungthong et al. 2010 measured two mismatches in an
  unmodified 30-mer, every sample detected but the Ct gap about 3.7 wider), 3 or more a likely
  failure (expert judgement, the standing the MGB 2+ rule already had). MGB probes are unchanged.
  The detectable percentage does not move: at risk and likely failure both count as not detected.
- **The probe-deletion classes say where their data stop** (rule R5c; user question 2026-10-06,
  advisor literature search 2026-10-07). The classes are unchanged. A site's note now says when it
  falls outside what Otwell et al. 2025 measured: an MGB probe or one shorter than 25 nt ("no
  measured data"; no study has measured a deletion under an MGB probe), and a deletion of 2 or 5
  bases ("interpolated": 1, 3, 4, 6, 7 and 8 were tested). The report and the documentation state
  the calibration conditions (25-28 nt linear probes, 55 C annealing, 50 cycles), which are
  permissive, so the thresholds are upper bounds on tolerance.

- **The progress log moved into the knowledge bundle** (user, 2026-10-04): every entry of
  `docs/PROGRESS.md` is now its own page in `docs/knowledge/sessions/` (moved verbatim), with
  `docs/knowledge/status.md` as the current state to read first; `log.md` is generated from the
  session pages, and concepts cite the session they come from, which links back under "Related"
  (checked by a test). `docs/PROGRESS.md` is a pointer. CLAUDE.md says to read status.md and the
  newest session pages at the start of a session and to update them before ending one.
- **A fragment not in the assembly counts as "region not found"** (user decision 2026-10-02,
  after the Legionella breakdown: 161 of 4,441 cut genomes): a genome whose every copy has only
  the sequence beside the fragment at a contig end, with no fragment base assembled, no longer
  counts as undetermined. It leaves the whole-fragment tables and the channels' undetermined
  counts (a channel sees no locus: a draft is "no locus", a complete genome not detected), and
  the coverage row "Region not found" names how many (`coverage.not_assembled`). Every other
  cut genome stays undetermined.
- **A terminal T-T, T-C or C-T primer mismatch is "at risk", not "likely failure"** (rule R1;
  user decision 2026-10-02, theory-review item 2): Stadhouders 2010 says "avoid" but measured
  3.8-4.8 Ct, Kwok et al. 1990 (Table III) amplified all three like a perfect match, and Huang
  et al. 1992 found C-T the most easily extended mispair. Terminal A-A/A-G/G-A/G-G/C-C stay
  likely failure and terminal C-A/A-C/G-T/T-G stay tolerated; the class note names all sources.
  **Changes results**: genomes whose only defect is such a mismatch are no longer escapes
  (still not detected, as at risk).
- **One mismatch under the MGB of an MGB probe is "likely failure"** (rule R9; user decision
  2026-10-02, theory-review item 1, after the full text of Kutyavin et al. 2000): a single
  mismatch in the 3'-most 7 nt of a probe with a 3' MGB, where Kutyavin measured far stronger
  discrimination and a 12-mer lost its signal at 55-70 C, was undetermined and is now likely
  failure; one further toward the 5' end stays undetermined. **Changes results**: such genomes
  move from undetermined to escapes, and leave the undetermined count.

### Fixed
- **A run crashed on a gapped partial BLAST hit** (live VZV run, 2026-11-17, after the review
  fixes): its worst-case site carried an oligo string shorter than the genome string, and the new
  off-target grading zipped them strictly. The strings now line up, worst-case sites keep the
  level rule (their unread bases are assumed to fit, so grading them would hide a cross-reaction),
  and a site with unequal strings is graded by level instead of stopping the run.
- **The code review of 2026-11-17, of the whole project:**
  - A RID NCBI called UNKNOWN (also how a status page without a status reads, e.g. an error
    page) was resubmitted every minute with no deadline; now once per run, then an error.
  - The degenerate variants of a primer that reach one site are one site: one off-target product
    is counted once (it was counted once per pair of variants, up to 64 times with the HSV-1
    primers, and filled `max_amplicons` and the partner-scan windows).
  - The variant figures and the coverage check count the stored records NCBI lists in the run;
    records no longer listed (withdrawn, replaced, or outside a narrowed
    `variants.nucleotide_query`) are left out and counted in the report, and a listing cut by the
    per-run budget is never complete.
  - R6 in an MGB probe: an ambiguity code anywhere in the site is graded both ways (one at -6 or
    -7 read as a match, though one mismatch under the MGB is likely failure).
  - A record whose window around a BLAST hit could not be fetched is tried again on the next run
    instead of being stored as "not found"; after two failed runs it counts as unavailable.
  - Nucleotide UIDs looked up once are kept beside the store: a later run summarises only new
    records instead of every listed one.
  - The inclusivity status window ends at the latest release year listed (the current year), not
    at the last year with data, as the rule and the report say; window spans name the whole window.
- **The GUI container could not resolve NCBI's hosts** (user's NAS, 2026-10-23: "Temporary
  failure in name resolution" from the GUI right after the container was recreated, while the NAS
  itself and a plain `docker run` of the same image resolved them). The compose network answers
  name lookups through Docker's own forwarder (127.0.0.11), and that is what failed; the GUI
  service now uses Docker's default network (`network_mode: bridge`), the route `run_assay.sh`
  uses. The port mapping is unchanged. The cause on the NAS side is not known.
- **The second review of 2026-10-23, of the fixes of the first:**
  - `search.result_format` still accepted JSON2, which NCBI returns as a ZIP archive (recorded
    by the smoke test); only JSON2_S is accepted, and BlastRunner raises an `InputError` for
    anything else rather than a bare `ValueError`.
  - The GUI's run plan still refused an assay whose only search is an unresolved exclusivity
    list; it uses the same rule as the command line now.
  - An upload sent in chunks carries no Content-Length, so the route's check could not stop
    Starlette spooling it: the GUI now has a request-size limit for every request
    (`gui/limits.py`, 4 MB), counted as the body arrives, answering 413.
  - The note for a failed variant analysis blamed `search.target_tier: false` also when the assay
    has no target taxid; it names the real reason.
  - A dry run whose only search is the unresolved exclusivity list now says that the run stops if
    none of its names resolves.
  - Cleanup: one wording of the 1 MB limit, one relevance rule for hits, a dead condition, and a
    needless `noqa` in a test.
- **Nine findings of the code review of 2026-10-23** (everything since the review of
  2026-10-08):
  - `search --dry-run` refused an assay whose only off-target tier is its exclusivity list: a
    dry run cannot resolve the organism names, and with the target tier off the plan looked
    empty. The plan now knows an unresolved list will be searched.
  - A truncated Taxonomy EFetch response raised a raw XML `ParseError` from the new lineage check,
    aborting a run after all its searches; it is an `NcbiError` now, which every caller handles.
    The ancestors and the lineages of a taxon now come from one EFetch, cached both ways, and only
    the organisms of hits that can become a site are looked up.
  - When the variant analysis fails, the record now says that nothing checked whether each oligo
    matches its target (the target tier being off).
  - A BLAST hit without any record description was silently dropped by the lineage check; it now
    counts as inside its tier, as the rule says.
  - `search.result_format` accepted XML2 and XML2_S, which nothing parses and which let NCBI's
    HTML error page be cached as the result; only JSON2_S and JSON2 are accepted now.
  - `scripts/blast_queue_check.py` polled its control search the moment it was issued (a first
    UNKNOWN wasted the one submission) and could print "None records"; its guidance also still
    blamed the slower queue alone, after NCBI named its own change as the cause.
  - The upload form spooled any body before the 1 MB check and never closed the form; an
    oversized body is refused from its Content-Length, and the form is closed. The "Nothing to
    search" messages are shared constants instead of three copies.
  - Tests: the `cfg` fixture was session-scoped, so a test that changed it changed it for every
    later test (since 2026-10-23 the target tier was on in tests that assumed the default); it is
    per test now, which showed two tests passing only through that leak.
- **A QC check over its hard limit said "outside the preferred range"** (noticed on the HSV-1
  example, 2026-10-23: primer Tm 70.2 C against the 70 C limit, status FAIL). The hint text was
  fixed per check; it now follows the status: "outside the limit" for a FAIL, "outside the
  preferred range" (or length) for a WARN. The status itself was always right.
- **A hit from outside a tier's taxa was assessed as that tier's off-target site** (found in the
  influenza A run of 2026-10-21: the influenza A record MW220816.1 came back in the exclusivity
  search, which holds no influenza A, and the report concluded "the forward binds this tier
  perfectly"). NCBI's `ENTREZ_QUERY` restriction is not airtight. Every hit is now checked against
  the NCBI lineage of its own organism (cached), and one outside the taxa its tier searched is set
  aside and listed in the findings rather than assessed. Without lineages (a failed lookup) every
  hit counts, as before, and the findings say so. In that run it was harmless (no product), but a
  leaked target record could have shown as a false exclusivity product.
- **An HTML error page from a READY BLAST search was cached as if it were the result** (live,
  user 2026-10-09, a Giardia run: NCBI called RID CHAN7C89016 ready and then answered the
  `JSON2_S` request with "SYSTEM CAN'T PROCESS YOUR REQUEST, PLEASE CONTACT blasthelp"). The
  runner cached whatever the fetch returned before the caller parsed it, so one transient
  formatter failure stopped the run and then every later run too, being served the same page from
  the cache until its TTL expired. The fetch is now retried (`FETCH_ATTEMPTS`, 3) and the search
  submitted anew once if it was resumed from an earlier run; only a body that can be a report is
  cached, and a cached page from before this fix is ignored, so a rerun simply searches again. A
  search that keeps failing now says so with its RID and states that nothing was cached. The retry
  earns its keep: on the Giardia run of 2026-10-09 the same RID (CHCC1S18014) answered the first
  fetch with that page and delivered its report to a later attempt, so the run completed where
  before it would have stopped and poisoned the cache.
- **Three faults in that hold-back, and one in the degenerate-oligo Tm estimate**, from a code
  review of this session's work (2026-10-08):
  - `limits_need_complete_coverage: false` released only the Exceeds limit while the code,
    comment and configuration all described it as governing a Review as well. A Review now waits
    whatever the setting says (as it has since 2026-09-27) and the setting is documented as
    releasing the Exceeds limit, which is what it does.
  - **A probe channel could file a crossed limit on partial coverage**: `channel_verdict` knew
    nothing about coverage and the status is the worst of the whole-assay figure and each
    channel, so a multi-channel assay carried the status straight past the hold-back. The
    hold-back now lives in one helper (`variants.exhaustive.hold_back`) that both use, and every
    caller of `channel_verdict` passes coverage completeness.
  - The counts line read "the status stays Incomplete until they are" next to a deliberately
    kept Exceeds limit; its last clause now follows the verdict.
  - **An ambiguity code in the genome still reached primer3**, which can pair nothing with it:
    one N in a site read as a 13 °C drop in duplex Tm, and since the degenerate-oligo fix had
    unblocked the "Tm ≤ annealing" flag, that drop could trip it on a site R6 grades a match.
    The template is now resolved as well: an ambiguity code compatible with the oligo takes the
    oligo's base, one it contradicts takes a concrete base of its own.
- **Three more faults, in the fixes themselves** (a second review of the same work, 2026-10-08):
  `resolved_template` raised `KeyError` on a gap in the oligo opposite an ambiguity code in the
  genome (a base inserted in the template: it now takes a concrete base of its own); a channel
  Review raised only by a **signal outside its target** was held back for coverage, although more
  records cannot take a confirmed signal away (`_channel_limits` now says whether the detection
  figure alone crossed a limit, and only that is held back); and the counts line was still written
  from the whole-assay verdict, before the channels could raise it, so a channel's kept Exceeds
  limit could be filed next to "the status stays Incomplete until they are" (the coverage block
  now runs after the channel block).
- **Three statements corrected**: `grade_probe`'s docstring still described the old probe rule;
  the deletion note named "1, 3, 4 and 6 nt" as Otwell's measured lengths against 1, 3, 4, 6, 7
  and 8 everywhere else; and the influenza example put PfluA2's mismatch 3 nt from its 3' end
  where it is at position 21 of 22, so 2 nt.
- **The duplex Tm of a degenerate oligo was measured against a baseline about 15 °C too low**
  (found from two influenza rows that were drawn identically but read ΔTm -3.6 and +0.0 °C).
  The perfect-match baseline was the oligo against its own reverse complement with the degenerate
  codes still in it, and primer3 cannot pair a Y with an R: for RfluA the baseline came out at
  49.3 °C where the primer's two resolutions melt at 63.0 and 64.5 °C, so every ΔTm was
  positive-biased, the absolute Tm was not credible, which member the template took decided the
  figure, and the "Tm ≤ annealing" flag could never fire (it needs the baseline above the
  annealing temperature). A degenerate oligo is now resolved against the template first - the
  template's base where the two are compatible, expanded where they are not, the best-binding
  member winning - so both of those rows read ΔTm -0.7 °C at 62.2 and 63.8 °C. Affects any assay
  with a degenerate oligo (of the examples, influenza A and enterovirus); ΔTm, ΔG and that flag
  are the only things that move, never a class.
- **A base that matches only through a degenerate code is written out instead of a dot**
  (user, 2026-10-07: "first 2 rows seems the same but have different delta Tm"). In the compact
  alignments such a position is now a grey letter - a match, but not the same base - and
  `site_changes` names it (`-9 Y=T`, against `-9 Y/C` for an incompatible one), so two site
  variants that differ only there are told apart. Covers the oligo's own degenerate codes and
  ambiguity codes in the genome.
- **The bracketing homopolymer figure counted the genomes judged from parts as not detectable**
  (found in the Legionella run of 2026-10-07, which read "44.7% if single-base run-length
  differences were tolerated" against 94.0% with them not tolerated: impossible over one cohort,
  since tolerating a run-length difference never loses a genome). `n_detectable_other_rule`
  omitted the `judge_from_parts` term that `n_detectable` carries, so every genome counted from
  its parts was missing from the figure's numerator - 2,928 of them in that run. It now judges
  from parts under the other rule as well (user decision 2026-10-07, option 2), so a genome whose
  parts are detectable only when a run-length difference is tolerated is counted too. Only
  `inclusivity.bulge_alternative` and the "Homopolymer setting:" rationale line change; the
  headline, the per-year table, the channel figures and every class are unaffected.

- **Records EFetch returns under a pipe-delimited identifier are assessed** (user's
  E. histolytica run, 2026-10-05): a record whose sequence comes from a PDB structure is listed
  by ESearch as `9V29_sa` but returned by EFetch as `pdb|9V29|sa`, so the fetched sequence was
  never matched to the accession asked for. Such records counted as "EFetch returned no
  sequence" and were retried on every later run, so a run could never assess them and the
  coverage stayed incomplete for good (45 of 2,345 records in that run). A FASTA record is now
  indexed under both forms of its identifier.

- **The report's probe rule sentence** still said an MGB probe with one mismatch is undetermined
  and that no published probe rule was used; it now states the position-aware rule (Kutyavin
  2000).
- **The whole-fragment tables no longer grow too wide** (user, 2026-10-03, Neisseria run of
  2026-10-02: "Needs attention" was 1,843 px wide): in each site cell the class and the variant
  frequency stay on the first line and the duplex Tm note (ΔTm, "Tm ≤ annealing") moves to its
  own line; only the alignment never wraps. The notes under the record count wrap, the types
  column gets more room and the release dates no longer break. Measured on that report: 1,406
  px at most, rows about 40% lower; it fits a 1,440 px window.
- **The summary row names every kind of undetermined genome** (user, 2026-10-02): it named
  only the copies possibly unassembled ("1 copies possibly unassembled" of 1,426 undetermined
  in Legionella) and left out the genomes with the region cut or hidden by N; it now lists
  them as the rationale does.

## [2.1.0] - 2026-10-02

A browser interface for one user, behind a password, for a LAN or VPN (steps G1-G5 below):
edit assay files with live checks, see the search plan and confirm it, run one assay at a time
and follow its log, read the reports and download the records, and change the password and the
configuration. It runs the command line itself and writes the same records; the analysis is
unchanged from 2.0.0. Install the optional `gui` extra or use `docker-compose.yml`.

### Added
- **Browser interface, step G5: Settings and documentation** (user go-ahead 2026-10-02): change
  the password (the current one asked, with the same brake as sign-in); every session carries
  a fingerprint of the signing key, so a new password ends every other session at once, also
  when set with `gui set-password` while the GUI runs. Edit the configuration file runs use,
  checked as a run loads it before saving, previous version kept in `work/gui/history/`. NCBI
  email and key reported as set or not set only. Storage of the cache, records, logs and assay
  files measured on request (stops after 5 s) with the free disk space. Wiki page *Browser
  interface*; README and USER_GUIDE sections.
- **Browser interface, step G4: results** (user go-ahead 2026-10-02): every record under
  `work/results` per assay (mode, version, review and inclusivity status, genomes assessed),
  a record page with its checks, the record's `report.html` shown in the page and its files to
  download (report.html, results.json, results.xlsx, hits.tsv only). The report is served with
  its own policy (no scripts, nothing loaded from elsewhere, framed by the GUI only, links in
  a new tab) in a sandboxed frame; the file on disk is unchanged. The dashboard and finished
  runs link to their record.
- **Browser interface, step G3: runs** (user go-ahead 2026-10-02): New run (valid assay files,
  QC only, `--resubmit`), the search plan shown before anything is sent (oligo sequences and
  planned searches per tier, as `--dry-run`), Confirm and queue (the assay file is copied as
  confirmed; a file changed after planning must be planned again). One run at a time from a
  queue kept in `work/gui/jobs/`; each run is `qpcr-assay-check run ... --yes -v` in its own
  process with its log in `work/runs/`, like `scripts/run_assay.sh`. Run page with stages and
  the latest count read from the log, the log as it grows, cancel (Ctrl-C first) and start
  again; runs left running when the GUI stopped are marked interrupted. The dashboard shows the
  run in progress and the queue.
- **Browser interface, step G2: Assays** (user go-ahead 2026-10-02): the assay files in
  `work/assays/`, a new one from the commented template, a copy of an example (`--examples`,
  mounted from `docs/examples` by `docker-compose.yml`). Editor with a Form tab (name, target,
  template, annealing, oligos, exclusivity organisms; changed in place with ruamel.yaml, so
  comments and layout stay; renames follow into loci, channels and evidence) and a YAML tab
  checked as you type. Beside both: the command line's validation with the run's configuration
  (`work/config.yaml` or `--config`), the oligo QC flags and the parsed loci and channels. Saves
  keep the previous version in `work/assays/.history/`; delete moves to `.deleted/`. **Run QC
  only** writes an evaluation record as `run --qc-only` does and shows its tables. New
  dependency in the `gui` extra: ruamel.yaml.
- **Browser interface, step G1** (user decision 2026-10-02; design from the approved mockup):
  `qpcr-assay-check gui serve` and `gui set-password` (optional extra `gui`: FastAPI, uvicorn,
  python-multipart, itsdangerous). One password, stored only as a salted scrypt hash with the
  session key in `<work>/gui/auth.json` (mode 0600); the GUI does not start without it.
  Signed session cookies (HttpOnly, SameSite=Strict, optional Secure), signed out after 8 hours
  without activity, a form token on every POST, a growing wait after three failed sign-ins,
  strict Content-Security-Policy. Dashboard with the latest record per assay (status per
  check, the inclusivity headline) and the recent records under `work/results`. Light and dark
  theme, works at phone width; IBM Plex fonts ship with the package (SIL OFL 1.1).
  `docker-compose.yml` for a NAS (port 8080, LAN or VPN only); the image installs the extra.
  `work/` is now in `.gitignore`. The container user comes from `QAC_UID`/`QAC_GID` in `.env`
  (`UID` is read-only in the Synology shell, first try on the NAS 2026-10-02), and
  `gui set-password` explains a folder it may not write instead of a traceback. The port on the
  host is `QAC_PORT` in `.env` (default 8080), so the compose file needs no local edits.

## [2.0.0] - 2026-10-02

A generic assay model and an exhaustive, genome-by-genome analysis replace the sampled
inclusivity of 1.x. **Breaking:** assay files gain `loci:` and `channels:` (1.x files without
them still load as one locus and one channel); the `panel` command, the run history,
`variants.source: blast_hits` and `inclusivity.sample_per_window` are gone; the region store
changed format, so every genome is scanned again once. Results of 1.x and 2.0 are not
comparable. Highlights: chain locator for every copy of a multi-copy target, one documented
outcome per genome, per-channel detection, mismatch classes calibrated on wet-lab data
(Otwell 2025), BLAST score floors and a partner scan for specificity, ΔTm/ΔG per variant,
collection date as a second axis, and bracketed undetermined counts. Live checks on three
assays (enterovirus, *N. gonorrhoeae*, *Legionella*) are summarised in docs/PROGRESS.md.

### Added
- **Two independent reviews of the theoretical background** (2026-10-01), kept verbatim in
  `docs/reviews/` with a comparison and the list of what was taken up.
- **Probe-site deletions graded from measured data** (rule R5c, Otwell et al. 2025): 1-5 deleted
  bases `at_risk`, 6 or more `likely_failure` (the assays disagree at 6; the worse is taken), a
  deletion with three or more mismatches `likely_failure`; insertions stay `indeterminate`.
- **Undetermined genomes bracketed and limited** (theory reviews 2026-10-01): the whole-fragment
  and channel statuses give the percentage if every undetermined genome were an escape and if
  every one were detected; above `inclusivity.max_undetermined_percent` (25) undetermined, the
  status is INCOMPLETE instead of a percentage verdict. The live Legionella genus channel (7,444
  undetermined against 4,337 judged on 2026-09-30) would be INCOMPLETE.
- **"Tm ≤ annealing" flag** next to the class for unmodified oligos whose predicted duplex Tm is
  at or below the annealing temperature (information only), and **"ΔTm not applicable"** for
  oligos with MGB, LNA or similar modifications (report and workbook).
- **Collection date as a second axis** (user request 2026-09-30): genomes released in the
  report's window are also counted by the year their sample was collected, with "collected
  before the window", "no usable date" and "not read yet" apart, in a table under the
  whole-fragment year table, the workbook and one rationale line. Sources checked live on
  2026-09-30: `assembly_info.biosample.collection_date` in the Datasets report, and the
  `collection_date` pair of the Nucleotide ESummary `subtype`/`subname` lists. Dates are read
  while listing (every run lists) and kept beside the region store
  (`<store>.jsonl.dates.json`), so stored genomes get theirs without a new download or scan.
  Information only: the inclusivity status stays per release year.
- **ΔTm and ΔG next to each variant's class** (user request 2026-09-30): every site variant in
  the variant summary (per oligo, whole fragment, per channel) carries the duplex Tm, ΔTm against
  the perfect match and ΔG, from the nearest-neighbour estimate the specificity assessment
  already used (`specificity/duplex.py`, cached per distinct variant). Shown under the class in
  the report and as columns in the workbook. Information only: the class stays the judgement;
  modifications such as MGB are not modelled (stated in the report).
- **Score floor per search** (user decision 2026-09-30, after the smoke test's E-value sweep):
  the BLAST parser reads NCBI's search statistics (`search.stat`: effective search space,
  lambda, kappa); the specificity result gives, per tier and oligo, the smallest raw score the
  search could report at the E-value cut-off and the most mismatches a full-length site can carry
  and still always be reported (`score_floors`, a "Reported down to" column, one INFO finding per
  tier). Checked against the sweep: predicted 10/8/7 at EXPECT 1e3/1e4/1e5, reported 10/8/7.
  The first limitation line now points to these figures instead of a fixed worst case.
- **Partner scan** (same decision): next to every off-target primer site of at least warning
  level that forms no product, the sequence a product could span is fetched and the partner
  primers are aligned in it end to end; probes are re-aligned inside every off-target product
  without probe signal. Sites found this way have source `scanned`. At most
  `specificity.partner_scan_max_windows` (1,000) primer sites per run; beyond that the
  specificity result is INCOMPLETE. EXPECT stays 1000 (1e5 nearly filled the hit list).

### Fixed
- A virus assay's report said "Target on a plasmid: yes": patent Nucleotide records titled
  "... mutant RNAs, and plasmids" were taken for plasmids (substring match), and for
  Nucleotide records only such titles gave a molecule, so they decided the majority (live
  enterovirus run, 2026-09-30). The word must be "plasmid" itself, and plasmid logic applies
  to genome assemblies only.
- The score floors all read "not known" in the live enterovirus run: NCBI reports the search
  space as 0 for each query of a multi-query search (checked in the user's cache,
  2026-09-30). The space is now derived from the reported alignments (E = K x space x
  e^(-lambda S), largest over the alignments; checked against the single-query sweep), or
  bounded from above by query length x database length when there is none; the report marks
  which ("space from hits", "upper bound").
- The partner scan took a run of N (unknown bases) for a perfect primer site: an N was
  compatible with every base, so a 21-N stretch 1.5 kb downstream on PX731700.1 (rhinovirus A7)
  gave a predicted 1,506-bp "likely detected" product in the live enterovirus run
  (2026-09-30). The scan now scores and counts unobserved template bases as mismatches;
  BLAST-reported sites are unchanged.
- Code review of the new specificity code (2026-09-30): the probe re-alignment added the best
  alignment even when it could not bind (now only sites of at least warning level); the partner
  scan's duplicate check ignored the search tier, so a record in two tiers lost its product in
  the second; zero or invalid BLAST search statistics would have stopped the assessment (now
  "no statistics"); product fetches were not counted against `partner_scan_max_windows`, a
  tier whose product list was cut was scanned for nothing, and primer sites without accession
  went uncounted; scanned sites had no source label in the report; the limitation text claimed
  the scan ran when it was switched off; "always reported" now says "unless cut from the full
  hit list" where the list was full; collection years after the window count as "no usable
  date".

### Changed
- **Genomes detectable from parts count as detected by default** (user decision 2026-10-01):
  `variants.judge_from_parts` now defaults to `detectable`; `undetermined` restores the old
  behaviour.
- **Genomes whose region is cut by a contig end or hidden by N count as undetermined in the
  whole-fragment table and the collection axis**, as they already did in the channels (user
  decision 2026-10-01): the two figures no longer disagree, and the undetermined limit applies
  to both.
- The Otwell comparison (MISMATCH_CLASSES section 11, wiki) is called a calibration, not a
  validation: the rules were adjusted after seeing it. The report and wiki say the classes
  concern detection, not quantification (Bru et al. 2008).
- **More than 4 primer mismatches beyond -16 are at least `at_risk`** (R3b; code review and user
  decision 2026-09-30): Otwell 2025 measured 3-4 of them only. No outcome of the Otwell
  comparison changes.
- **Primer mismatch classes after a comparison with wet-lab data** (Otwell et al. 2025, Front
  Cell Infect Microbiol 15:1524025, 132 synthetic templates of 16 SARS-CoV-2 assays; user
  decision 2026-09-30; docs/MISMATCH_CLASSES.md section 11):
  - rules R3 and R8 count only mismatches within the 3'-most 16 nt, the region Lefever 2013
    tested; mismatches beyond it are `tolerated` alone and give at least `at_risk` with one
    within it (new rule R3b);
  - 3 mismatches within that region with none in the last 5 nt: `likely_failure` (was
    `at_risk`);
  - the 4-adjacent exception does not apply with further mismatches beyond -16.
  Before, 7 of 52 `likely_failure` templates showed no measurable shift; after, all 9 were
  delayed by at least 3 Ct or undetected, and `detectable` still held.

### Added
- **Fallback search for divergent copies** (advisor subagent, 2026-09-30, measured). Where no
  candidate has 32 anchored fragment bases (the trigger of the N-tolerant search, a scan
  setting) and nothing is hidden by N, the genome is searched again with 12-base exact seeds;
  chains with at least two exact blocks in the fragment are stored, and one counts as a copy
  with identity >= 0.75 and 16 anchored bases (`variants.min_copy_identity`,
  `min_identity_anchored_bases`, applied at assessment, so they change without a new scan). Live enterovirus run: EV-C105, EV-C117 and HEV-C records share no 16-mer
  with the fragment (identity 0.78-0.82) and were counted as "region not found" instead of
  being judged; the fallback finds them. Measured on shuffled decoys: 0 false copies in about
  73,500 virus-sized and 40 bacterial scans (chance chains with two blocks reached identity
  0.64, real copies 0.78 and up); about 5 ms per 7 kb record, 1.1 s instead of 0.9 s per
  3.4 Mb genome. Fallback chains are never counted as related regions, nor is a candidate at a
  copy's place; the N-tolerant search keeps 16-base seeds. The report counts copies found
  only this way.
- **"Region present, fragment not locatable"**: genomes without a copy whose flanks were found
  are counted apart from "region not found", and the inclusivity rationale gives the figure if
  they were all escapes.

### Changed
- Store format 4 (fallback copies): **every genome is scanned again once**.

### Fixed
- **Code review of the overhaul** (2026-09-29):
  - A copy partly hidden by N is no longer pushed out by a weaker candidate at the same place
    that is not a copy; the scan keeps both and the copy rule picks (`chain.copies_of`).
  - The scan keeps every chain anchored in the context, so `variants.min_context_bases`
    really applies without a new scan. The N-tolerant search runs when no candidate has 32
    anchored fragment bases, a fixed scan setting in the store key, so
    `variants.min_anchored_bases` can change without a new scan too.
  - An assay file without `loci:` whose `target.gene` is longer than 60 characters loads
    again (the locus name is cut to 60).
  - The store format is now version 3: **every genome is scanned again once**.
  - Report: a tier with a predicted product no longer also says "so no product is
    predicted" when both primers have a perfect site (live Neisseria report, 2026-09-30);
    the count of genomes with a set-aside non-copy region is no longer shown (nearly all).
  - Summary: when only a channel makes the inclusivity status Review or Exceeds limit, the
    row names that channel instead of "a single release year below 80%" (live Legionella
    report, 2026-09-30).

### Removed
- **Run history and the comparison with the previous run** (overhaul step 7a; user decision
  2026-09-29): no "history" section, summary column or workbook sheet. The incremental cache
  stays, so a later run only downloads new genomes.
- **The `panel` command** (overhaul step 7b): per-channel detection (step 6) covers assays
  with several targets in one run.
- **The old region store, rescans and seed-cluster locator** (overhaul step 7c): the chain
  locator and store v2 replace them. Old `variants/` cache files are no longer read and can be
  deleted.
- **The sampled inclusivity from the target tier's BLAST hits** (overhaul step 7d):
  `variants.source: blast_hits` and `inclusivity.sample_per_window` are refused as unknown
  settings. Inclusivity and the variant summary come only from the exhaustive analysis
  (`datasets` or `blast_partitioned`). When it cannot run, the report says inclusivity was not
  assessed and why.

### Added
- **Report and workbook per channel** (overhaul step 6). When an assay has more than one
  channel, or a channel whose target differs from the searched taxon (e.g. Legionella: a genus
  channel and an L. pneumophila channel), the report shows "Detection per channel" (target
  genomes detected / not detected / undetermined / drafts without the region, signal in the
  other genomes of the scan, status with your inclusivity limits), the summary gets one row per
  channel, and the workbook a "Channels" sheet. Each channel's status also counts in the
  inclusivity status (the worst of the whole-assay figure and every channel; never better).
  Predicted off-target products name the channels whose probes bind inside them (report and
  workbook column "Channels").
- **Per-channel outcomes** (overhaul step 5c): every channel of the first locus is judged over
  every scanned genome (`coverage.channel_results` in results.json; shown in the report from
  step 6). Target genomes (in the channel's target taxon, from the genome's NCBI lineage when
  that differs from the scanned taxon) are detected, not detected, undetermined or 'no locus';
  a complete genome without the locus counts as not detected (user decision 2026-09-29: a
  possible deletion). Other genomes of the scan give signal or silent (e.g. the L. pneumophila
  channel on the other Legionella species); out-of-scope taxa count for information only.
- **The analysis runs on the chain locator and store v2** (overhaul steps 5a/5b). Genomes
  (assemblies and Nucleotide records) are scanned with the chain locator into the new store;
  the flanks come from the locus's context accession around the fragment's best copy (fetched
  once; a failed fetch stops the variant analysis instead of scanning everything again without
  them). Each oligo is placed through the nearest exact block of its copy, so a copy longer or
  shorter than the reference is judged at the right sites (live: the single offset misplaced
  518 of 1,132 Legionella sites). The copy rule (a/b/c) is applied at assessment time
  (`variants.min_anchored_bases`, `min_context_bases`, `min_copy_identity`,
  `min_identity_anchored_bases`), so changing it needs no new download. A failed download batch
  is retried in halves; sequence reports are fetched for genomes with more than one sequence.
  `variants.seed_step` is now 2. A fragment without any exact 16-mer left is still found
  through N-tolerant seeds and reported as hidden by N. **The first run with this version scans
  every genome again** (a new store; the old `variants/` files are no longer read).
- **Store v2** (overhaul step 4; `variants/genomestore.py`, not wired in yet): one file per
  locus definition with a header (schema version and key: references with their context, scan
  settings, taxon, source). A file with another key or no header is set aside and every genome
  is scanned again (no rescans, no migration). Each genome keeps every chain candidate with its
  evidence and molecule, and its sequences, length, N and gaps; failed downloads are counted
  with their reason. `DatasetsClient.sequence_roles` reads the Datasets sequence report (role and
  molecule type per sequence, paged, one assembly per request; verified live 2026-09-29).
- **Chain locator** (overhaul step 3; `variants/chain.py`, not wired in yet): every copy of a
  locus is found as a chain of exact blocks in the same order on the reference and the genome,
  from 16-mers every 2 nt in the fragment and, when a context accession gives them, in the
  sequence on either side (sparse seeds genome-wide, dense seeds near a hit). Coordinates are
  signed (a copy cut by a contig end keeps its true start), each copy keeps its anchors, the
  anchored fragment and flank bases, identity along the chain, and the N inside and next to it.
  `is_copy` applies the rule (a) 32 anchored fragment bases, (b) 32 anchored flank bases with
  the fragment touched, flanked on both sides or cut, or (c) identity 0.75 with 16 anchored
  bases; it can change without scanning again. About 2.6 s per 4 Mb genome with context,
  1.7 s without.
- **One genome outcome** (overhaul step 2): `genome_outcome` decides once what an assessed
  genome counts as (detected, not detected, undetermined, possibly unassembled, detectable from
  parts), and the coverage and escape lists, the per-level table, the whole-fragment years and
  the panel all read it; before, the same precedence was written out in five places. No count
  changes.
- **Loci and channels in the assay model** (overhaul step 1, 2026-09-29; advisor subagent;
  user decisions). An assay now has one or more `loci` (amplified regions: primers, the probes
  in the product, reference fragment(s), an optional `context_accession`, the taxon searched)
  and one or more `channels` (one per reporter dye: its probes and its own `target_taxid`).
  Files without them load unchanged, as one locus and one channel per reporter with the
  assay's target. Checks: every oligo in a locus, each probe in one locus and one channel, one
  dye per channel, no two channels on one dye, forward and reverse primers per locus. The
  analysis still reads the first locus (a warning names the others) until the per-locus and
  per-channel analysis is built. The Legionella draft now uses a genus channel (VIC, 444) and
  an L. pneumophila channel (FAM, 446), with context from NC_002942.5.
- **Copy similarity threshold** (advisor subagent, 2026-09-28; user decision): a region found
  through the amplicon's exact seeds counts as a copy of the target only when it matches the
  reference fragment over at least `variants.min_copy_identity` (0.75) of the part it covers
  (banded alignment). A single chance seed pointed to an unrelated region in L. pneumophila
  GCF_000586155.1 (identity 0.57), which was judged instead of the target. Weaker regions are
  listed ("related regions, not the target"), never judged; a genome with nothing else is left
  out of the tables. The locator tries the next reference amplicon when the first finds only
  such regions. Measured: true Legionella copies 0.99-1.00, random sequence 0.56 +- 0.02, a
  real divergent N. gonorrhoeae opa copy 0.80. Not yet checked on enterovirus genotypes.
  Each copy's identity is computed once and kept in the region store (the first run with this
  version takes longer). A genome in an older store with several reference amplicons whose
  only stored regions are related is scanned once more, with the next reference.
- **Detectable from parts** (user decision 2026-09-28, option 1 of the contig-edge problem;
  advisor: its own class): in draft assemblies repeats such as the rRNA operons that carry the
  Legionella 23S-5S spacer break the assembly, so the fragment is split over two contigs while
  each oligo site is whole on one (GCF_000586155.1: forward primer and L. pneumophila probe at
  the end of contig051, the reverse primer at the edges of three other contigs). A genome whose
  copies are all cut by a contig end, or whose best whole copy fails, but that carries a
  detectable site of every role on the cut copies (each with 2+ exact seeds) is "detectable
  from parts" (every oligo site perfect or tolerated; named so on the user's request, first
  "judged from parts"). The sites may come from different copies, so by default it is its own class, left out
  of the percentages like the undetermined genomes (setting
  `variants.judge_from_parts: undetermined | detectable | off`). Shown in coverage, per level,
  per year, on the fragment rows, in the panel and the workbook (sheet "From parts"). Cut copies
  are placed again from the reference amplicon's exact k-mers, because the locator stores the
  start of a copy cut before the amplicon's start as 0.

### Changed
- **Every reporter channel on the whole-fragment rows** (user, 2026-09-28, Legionella genus VIC
  + L. pneumophila FAM probe): with probes in more than one reporter channel, each row shows the
  best probe site of every channel on the same copy (for a genome detectable from parts: on its cut
  copies, possibly different ones; report and workbook column "Probe per channel"); rows are
  grouped by all channels. Before, only the best-binding probe was shown,
  so the second channel was invisible.

### Added
- **Detection by assembly level** (advisor subagent, 2026-09-28): the coverage section gives
  genomes, detectable (%), escapes and undetermined per assembly level (Complete Genome,
  Chromosome, Scaffold, Contig), and every whole-fragment row the assembly levels of its genomes
  (report and workbook). Reason: in the draft GCF_000156755.1 the opa genes of N. gonorrhoeae
  sit in scaffold gaps (runs of N), so the tool judged the genome by the one divergent copy that
  was assembled and counted it as an escape; the top "Needs attention" row (1,278 genomes) has
  that combination. The breakdown shows whether such escapes occur in complete genomes too.
- **Copies possibly unassembled** (user decision after the live Neisseria run, 2026-09-28:
  the three largest likely-failure combinations, 1,278 + 903 + 505 genomes, occur in no
  complete genome): for a multi-copy target, a draft genome (Scaffold or Contig, more than one
  sequence or a copy cut by a contig end) whose best copy fails and that carries fewer than half
  the median copies of the complete and chromosome-level genomes of the run (at least 5 of them,
  median 2 or more) counts as undetermined, not as an escape, unless a complete genome fails with
  the same three sites. Shown in the coverage section, per assembly level, per year, on every
  whole-fragment row, and listed in the workbook (sheet "Unassembled"). Setting
  `variants.multicopy_unassembled: auto | off`. Deviation from the advisor's draft: N gaps are
  not required, because contig-level assemblies have none (their missing copies are collapsed
  or cut at contig ends); a fragmented draft is the evidence, so no genome is downloaded again.
  The `panel` command applies the same rule (these genomes are undetermined there too); the
  failing-pattern check compares the genome sites only, not which alternative oligo was chosen
  (code review).

## [1.5.0] - 2026-09-27

### Changed
- **Summary instead of an overall verdict** (user decision 2026-09-27, advisor subagent): the tool
  re-checks an assay in use and does not pass or fail it. The report opens with "Summary of this
  year's check": a table per thing checked (oligo design, each off-target tier, target detection
  over the summary window, coverage of the target, comparison with the previous run) with scope,
  result in numbers, comparison with the previous run and a status (no flags, review, exceeds
  limit, incomplete / not assessed), the findings behind it folded, and a reviewer's decision box.
  The verdict word, its bullet list and the "Sections evaluated" table are gone.
- Status names everywhere in the report and workbook: no flags / review / exceeds limit /
  incomplete; oligo QC checks are within / outside the preferred range / outside the limit.
  `results.json` keeps the internal codes (`verdict`) for comparison with earlier records and adds
  `overall.review_status`; exit codes unchanged (0/10/20/30), documented as flag levels.
- A first run is the baseline year and a run whose assay or configuration changed is "not
  comparable": neither holds up the review status any more (before: a first run was INCOMPLETE).
- Workbook: sheets "Checks" (the summary table) and "Findings"; "Review status" in "Summary".
- Oligo QC rules in the same words: "preferred 18–30 nt; limit 15–40 nt", "outside preferred at 5
  nt or more; outside the limit at 7 nt or more" (was PASS/WARN/FAIL). "No flags" is drawn in
  neutral grey, not in "passed" green.

### Fixed
- Summary table (code review): every required section's status is shown by a row, so the table
  can no longer read "No flags" while the status line does not (a specificity finding that
  belongs to no search tier, an organism list that was not searched). Target detection is
  Incomplete while not every listed genome has been assessed (per-run budget), unless already
  below the FAIL limit. With a changed assay or configuration the comparison stays out of the
  findings, and the workbook shows it as "Not comparable" (a first run as "Baseline"). Status
  cells in the workbook are coloured. Remaining PASS/WARN/FAIL wording removed from the terminal
  output, the QC section note, the structure findings and the user guide.
- Whole-fragment inclusivity status (code review): the summary sentence was finished before a
  single low year could raise the status, so it could say PASS above a WARN; it now names the
  final status. Years outside the window could raise the status; only window years count now.
- **Inclusivity verdict on the whole fragment** (exhaustive analysis; advisor's advice, user
  decision 2026-09-26): the genome outcome of the three sites together, pooled over the last
  `verdict_window_years` (3) complete release years plus the current year, undetermined left out
  of the denominator, at risk counted as not detected; fewer than `min_genomes_for_verdict` (100)
  genomes is INCOMPLETE; a single year with at least `min_genomes_per_year` (30) genomes below the
  FAIL limit gives at least WARN. Before, the worst oligo and year decided, so a year with 5
  records or one oligo's shortfall (ignoring the pair rule and lab evidence) set the verdict.
  The sampled source (`blast_hits`) keeps the old rule.
- Per-year whole-fragment table: percentages on the verdict's base (undetermined left out,
  shown as a count), the verdict-window years marked and a "Verdict window" row that gives the
  verdict's figure; per-year lines only when they change the verdict (user's Neisseria run:
  table 77.8% against 79.1% in the verdict for the same year).
- Mismatch-class text in the report brought up to date (R5b homopolymer bulges, MGB probe
  rules, gaps); oligo QC counts worded the same in the section table and the QC section; a probe
  Tm below the primers is "below", not "-7.0 °C above".

## [1.4.0] - 2026-09-26

Graded mismatch classes and a report built around the whole fragment. Every primer and probe site
gets a class (perfect, tolerated, at risk, likely failure, indeterminate) from Stadhouders 2010 and
Lefever 2013, with the primer-pair rule, MGB-probe rules, a graded homopolymer rule (R5b) and
laboratory evidence per variant; genomes are judged on their best whole-fragment copy. The report
leads with the whole-fragment table ("Needs attention"), compact variants per oligo, a
specificity summary per tier, taxa inside the target with roles (must not detect, out of scope),
a panel escape check, and is about 250 kB instead of 5 MB (no JavaScript). Checked live on the
N. gonorrhoeae and enterovirus assays.

### Added
- **Laboratory evidence per oligo variant** (advisor's advice, user request 2026-09-26): an
  `evidence:` list in the assay file (oligo, the variant as the report writes it, detected |
  not_detected, the lab's reference) replaces the in silico class for that exact variant (rule
  LAB: tolerated or likely failure) everywhere: variant tables, genomes, escapes, inclusivity,
  panel. The report lists each entry with the records it applied to and flags entries that
  match nothing; also in the workbook (sheet "Inputs").
- **Homopolymer length differences in primer sites are graded (rule R5b)** (user decision on the
  advisor's advice, 2026-09-26): one base with the run outside the last 3 nt = at risk; two or
  more bases, or a run reaching the last 3 nt = likely failure; no PCR study measured such
  bulges, so the class is ours and the note says so (docs/MISMATCH_CLASSES.md). Before, such a
  site was indeterminate (R5).
- **How far to trust run-length variants**: the report and workbook count the genomes with a
  run-length variant, those judged on such a copy, those whose detection depends on the bulge
  setting, those whose copies disagree, and the share per assembly level, with the most frequent
  variants (run length is a known sequencing and assembly error).
- **Inclusivity: whole-fragment table per year** (user, 2026-09-25; exhaustive analysis): each
  genome's outcome from its three best-copy sites together (detectable / at risk / likely
  failure / undetermined, primer-pair rule included), with a total over the years shown, before
  the per-oligo tables; also in the workbook (sheet "Inclusivity", oligo "whole fragment"). The
  genome outcome is shared with the whole-fragment variant table
  (`oligo.grade.combination_outcome`). The inclusivity verdict still uses the per-oligo
  percentages.
- **Hung BLAST searches are resubmitted** (`ncbi/runner.py`, `ncbi.resubmit_after_minutes`,
  default 90; `run`/`search --resubmit`): a resumed search NCBI has kept WAITING that long is
  submitted anew, at most once per run, instead of resuming the same RID forever (live: the
  enterovirus target search stayed WAITING for over 70 minutes across two restarts).
- **Panel-level escape detection** (`panel.py`, `report/panel.py`, `qpcr-assay-check panel`;
  FEATURE_IDEAS #1): a panel file lists two or more assay files for the same target; every
  genome all of them processed is judged per assay from the stored regions (best-binding copy,
  as in the assay reports) and classified as detected by every target, by some, by no target,
  or undetermined, per release year. HTML, workbook and JSON outputs; no NCBI requests.
- **Taxa inside the target that the assay must not detect** (`target.exclude_taxids`; models,
  search plan, inclusivity, partitioned variant analysis, report, workbook): left out of the
  target search, inclusivity populations and the Nucleotide listing with Entrez `NOT` (checked
  live for ESearch and BLAST), and searched as near neighbours so every oligo is checked
  against them. The region store is keyed by the exclusions. Not supported with the Datasets
  source. Worked example: `docs/examples/enterovirus_realt.yaml` (user-supplied in-house
  enterovirus assay; rhinoviruses excluded by taxonomy ID, since the name "rhinovirus"
  resolves to the genus *Enterovirus*).

### Changed
- Variants per oligo: each variant is a dotted line against the oligo in the column header, as in
  the whole-fragment table (user, 2026-09-26), with the changes written below it and the full
  alignment folded; the separate "Oligo" column is replaced by (1), (2) after the line.
- **History: off-target site changes condensed** (live Neisseria run: 1,450 single rows, mostly
  minor human sites, made the report 800 kB): one row per change, tier and organism for changes
  at warning or critical level, with the number of sites and records, levels, oligos and the most
  severe example; changes that stay at minor level are counted in one line (the report keeps only
  the closest minor sites per oligo, so they come and go). Every change stays in the workbook.
- **README rewritten** (user request, layout advised by the advisor subagent 2026-09-25): what the
  tool does in five points, the required statements, a worked example of the "Needs attention"
  table from the live enterovirus run (Markdown table plus a screenshot,
  `docs/images/needs_attention_enterovirus.png`), install, quick start, the report sections, the
  quality-system use and the limitations that change the interpretation. The former README's
  reference material moved, unchanged, to `docs/USER_GUIDE.md`; its development history is in
  this changelog and `docs/PROGRESS.md`.
- **Specificity section answers "is my assay still specific?" first** (user question, advisor
  2026-09-25): per searched tier one line: predicted products or none; for near neighbours
  which primer carries the discrimination and which oligos bind by design; the closest site of
  the discriminating primer; and whether any relevant alignment was left unassessed (and if so,
  whether that can concern the discriminating primer). "Rationale" is now "All findings".
  Searches: one row per tier with "Complete" (no full hit list, nothing cut), the target row
  shows its excluded taxa and "not used for specificity" instead of an INCOMPLETE chip, RIDs
  carry their date; hits and alignments per oligo are folded.
- **Critical probe sites are INFO by default** (`specificity.severity.probe_site_critical`, was
  WARN): a probe gives signal only inside a product, which the product findings judge; the
  message says so.
- RIDs are kept with cached BLAST results, so a run served from the cache still shows them.
- New limitation: products from one primer binding both strands are not predicted.
- Variants per oligo: variants at risk, likely to fail or indeterminate that occur in a single
  record are one row per class (with their main types) instead of a row each; in the live
  enterovirus run 30-52 rows per oligo were mostly such single records. Every variant stays in
  the workbook. A homopolymer note shows when hovering the site in the whole-fragment table.
- **Oligo quality control moved to the end** (user, 2026-09-25): just before Methods, with a
  one-line count (FAIL, WARN) and the checks, hairpins and dimers and the amplicon folded; they
  depend only on the oligo sequences and matter mainly when designing the PCR. Their findings
  still appear under the verdict.
- **Variants section reordered and shortened** (user proposal, advisor layout 2026-09-25): the
  whole-fragment table comes first as the main view; "Variants per oligo" follows as the
  reference for frequencies and history: per oligo one line "perfect in N of M records", then
  only the variants that are not perfect, worst class first (at risk, likely failure and
  indeterminate always; tolerated the 5 most frequent, the rest one row), each as its changes
  from the 3' end (e.g. "-3 C-A") with the full alignment and class note folded under it.
  In the whole-fragment table each site that is not perfect shows how often that site variant
  occurs among all records of the oligo; with sampled hits (`blast_hits`) a line states the
  records the fragment table covers against the per-oligo counts. The 0.1% lumping of the
  per-oligo tables is replaced by the tolerated top 5.
- **Report about 5 MB smaller** (user: report size): the one chart (oligo Tm) is inline SVG
  instead of an interactive Plotly chart, whose inlined JavaScript bundle was 4.8 MB of the
  5.1 MB report. The report contains no script; `plotly` is no longer a dependency.
- **Whole-fragment "Needs attention"** (live enterovirus run): the listed 30 combinations are the
  5 most frequent of each outcome, then the most frequent of the rest, shown worst outcome
  first; before, 30 single-genome failures pushed an at-risk combination in 283 genomes
  (Poliovirus 2) into a grouped row. The rest is one row per outcome with its main types.
- Whole-fragment header: alternative oligos are numbered after the sequence ("... (1)"), and
  each site line ends with that number, so the dots line up under the bases; the names are in
  the explanation above the table.
- **MGB probe with 2 or more mismatches is `likely_failure`** (was `at_risk`, which ranked
  milder than the single-mismatch "undetermined"; user proposal, advisor agreed 2026-09-25).
  Position-free; unmodified probes unchanged. Every probe class is labelled expert judgement
  with no quantitative source.
- Whole-fragment table: site lines in the same font size as the oligo in the column header, so
  they line up and read more easily; header oligos no longer wrap; the Types column is capped.
- **Whole-fragment table restructured** (user request; advisor layout, 2026-09-25): a summary
  line (records detectable / at risk / likely failure / undetermined); part A "Needs attention"
  lists every combination that is not detectable, worst outcome first (grouped by outcome and
  type only beyond 30 rows); part B "Detectable" shows the 10 most frequent and one summary row.
  Per combination: the genome outcome (worst site class, or the primer-pair rule), the class of
  each site, the one-line sites, records, the organism types and the release dates. The
  workbook sheet gains the outcome, the classes and the types.
- **Report layout** (user request 2026-09-25): page width 96rem (was 64rem); the whole-fragment
  table shows each site on one line against the oligo in the column header (dots for matches,
  highlighted letters for mismatches), so all columns fit; alignment cells no longer force a
  minimum width, and the organism column of the closest off-target sites is wider.
- **Undetermined genomes** (user decision 2026-09-25): a single mismatch in an MGB probe, or an
  ambiguity code in the genome near a 3' end, has no published basis either way; such a genome
  is now "undetermined" (its own row in the report) instead of an escape, and such sites are left
  out of the inclusivity percentage. Unexplained gaps still count as not detected.
- **Shorter, readable report** (user request 2026-09-25; layout advice from the advisor
  subagent): predicted off-target products and off-target sites are one row per search tier and
  species (identical products counted once, most concerning first, out-of-scope rows in a
  collapsed "also detects" block, an explicit statement when the must-not-detect taxa have no
  product); the per-taxid taxonomic breakdown moved to the workbook; closest off-target
  variants cut to 10; variants and fragment combinations below 0.1 % that are perfect or
  tolerated are one summary row (rare variants at risk, likely to fail or indeterminate are
  always listed); the Searches table wraps its taxa list (5 shown, the rest folded). Every row
  stays in the workbook (now also with the mismatch class) and hits.tsv.
- **Graded mismatch classes replace the "0-1 mismatch, clean 3' end" rule** on the target
  (`oligo/grade.py`, variant analysis, inclusivity, report, workbook; docs/MISMATCH_CLASSES.md;
  user decision 2026-09-25): perfect / tolerated / at risk / likely failure / indeterminate, from
  Stadhouders et al. 2010 (Table 1, Taq on DNA) and Lefever et al. 2013, both checked in full by
  the advisor subagent. Detectable = perfect or tolerated; the primer-pair rule (3 + >=2 or 4 + >=1
  mismatches) fails a copy. No lab-specific mix setting (user decision): the report prints the
  mix caveat instead. Class counts per year and a class on every variant row. Records made
  before keep their old inclusivity figure.
- **Roles for taxa inside the target** (`target.taxa`: `{taxid, role, reason}`, role
  `must_not_detect` | `out_of_scope`; after the advisor's review, user decision 2026-09-25):
  must-not-detect taxa are near neighbours as before; out-of-scope taxa get their own search tier
  whose findings are information only ("also detects"), so an assay that amplifies animal
  enteroviruses no longer fails for it. `exclude_taxids` remains the short form of
  must-not-detect. The report lists every taxon with its role and reason.
- **A critical primer site that forms no predicted product is WARN, not FAIL**
  (`specificity.severity.primer_site_critical_no_product`, default WARN; user decision
  2026-09-25): off-target priming without a partner cannot give a product; products still FAIL.
  This also applies to the exclusivity table.

### Fixed
- Specificity summary: when both primers have a perfect site in a tier (live enterovirus run: a
  rhinovirus fragment with a perfect forward site) no primer was named as discriminating and no
  closest site was shown. The closest forward and reverse sites are now always shown, and this
  case says so explicitly ("both primers have a perfect site in this tier, but never facing each
  other on one record").
- An oligo end without a partner base in the genome counts as a mismatch at that position, not
  as a gap, so e.g. a 5'-terminal overhang plus poly-A 7->8 is at risk (R5b) like the other 7->8
  sites instead of indeterminate. Runs of inserted or deleted bases are written once in the
  variant tables ("2-base insertion between -11 and -10", "-12 to -11 deleted (2 bases)").
- Assemblies whose download fails on repeated runs (2 attempts) count as "could not be
  downloaded": left out, listed, tried again each run, and no longer keep the variant analysis
  "incomplete" with "run again to continue" (live Neisseria runs: the same 39 failed every run).
  Failures are kept next to the region store (`*.failures.json`).
- A site with a gap was "indeterminate" whatever its mismatches (live Neisseria run: a probe
  variant with 7 mismatches and a gap). The mismatches are now graded first; when they alone make
  the site at risk or likely failure, that class stands ("plus a gap").
- The whole-fragment table crashed the report (`AttributeError: 'VariantRow' object has no
  attribute 'grade_rule'`) when a combination held an indeterminate site (live enterovirus run,
  2026-09-25); variant rows now carry the rule, and the test uses real rows.
- Second review (mismatch classes, report grouping): grading a worst-case site (window fetch
  failed, unaligned ends '.') crashed the run with a KeyError; its unaligned ends are now
  mismatches of unknown type. An ambiguity code near a 3' end no longer hides real mismatches:
  the site is graded with the code as a match and as a mismatch, and is undetermined (R6) only
  when the code decides between detectable and not. A year in which every record is
  undetermined gets no percentage (was 0 %, a false WARN or FAIL). The panel counts undetermined
  genomes as undetermined, not as escapes, and accepts assays whose target taxa differ only in
  the reason text. Target sites of the sampled variant analysis (`blast_hits`) are graded, and
  ungraded fragment combinations are "not classified", never shown as detectable. Out-of-scope
  window fetch failures are information only, and an out-of-scope search alone no longer counts
  as an assessed off-target tier. Grouped product and site rows that can fail the verdict are
  always shown (only the rest is cut after 15 rows); the "no product" line names the tiers
  actually searched. docs/MISMATCH_CLASSES.md now matches the code (R6, the R3 four-adjacent
  exception, class changes in the history not built yet).
- `specificity.max_amplicons` now applies per tier: in the live enterovirus run 500
  out-of-scope products (animal enteroviruses) filled the shared cap, made the products section
  INCOMPLETE, and could have crowded out products in judged tiers. A cut out-of-scope list is
  information only.
- Panel: a genome with no target region found anywhere, and (with Nucleotide records) a record
  without a region, no longer counts as "detected by no target"; that needs a real escape.
- Panel: assays with different record filters (nucleotide_query, current/atypical filters) or
  with exclusions on the Datasets source are refused up front; rows show the newest accession
  version any store holds; one shared E-utilities client.
- `target.exclude_taxids` must lie inside the target taxon (checked against NCBI Taxonomy,
  cached): an ancestor would have emptied the target search.
- A BLAST search that will be resubmitted (the 90-minute rule or `--resubmit`) now counts as
  sending, so the user is asked first unless `--yes` is given.

## [1.3.0] - 2026-09-25

Several oligos per role with names, assay-specific settings, and multi-copy targets judged by
their best-binding copy.

### Added
- **Several oligos per role and oligo names** (`models.py`, `oligo/qc.py`, `oligo/amplicon.py`,
  specificity, variants, report; v1.3.0 step 1): a role takes a plain sequence (unchanged), one
  named oligo, or a list of named oligos, which are alternatives in the same reaction mix. Probes
  may carry their own reporter, quencher and modifications. New optional `reference_amplicons`
  (one per lineage). QC checks every oligo, every dimer across the whole mix and the Tm spread per
  role; each oligo is placed in the reference it fits best (an alternative that fits none is a
  WARN when another oligo of its role fits; a reference without a primer pair is a WARN). BLAST
  queries are labelled by oligo name and roles come from the assay, not from the label; products
  pair any forward with any reverse primer and name the oligos. In the variant analysis and the
  sampled inclusivity, the best-binding alternative counts for each record, and variant rows name
  it. Existing assay files work unchanged; saved records load again. Worked example:
  `docs/examples/neisseria_gonorrhoeae_two_probes.yaml` (now accepted by the tool).

- **Multi-copy targets, coverage per oligo, escapes** (`variants/exhaustive.py`, report,
  workbook; v1.3.0 step 2): every stored copy of the region is assessed with every alternative
  oligo, and each genome is judged by the copy the assay binds best (earlier versions used the
  copy found most confidently, which understated inclusivity for multi-copy targets such as the
  N. gonorrhoeae assay: 22,248 of 22,255 genomes had more than one copy). New report table and
  "Copies and coverage" sheet: copies per genome, genomes whose best copy differs from the first
  found, coverage per oligo and "only this oligo", genomes no oligo of a role covers, probe
  channels by reporter with `variants.probe_channels: any | all`, and the escapes (no
  detectable copy). Up to 20 copies per genome are now stored (5 before); genomes stored with
  the old limit are downloaded and scanned again once, within the per-run maximum.
- **`variants.homopolymer_bulges_detectable`** (default `false`, strict): whether a site that
  differs only by a single-base run length, without any mismatch, counts as detectable for the
  best copy, coverage and escapes. The report and workbook show the genomes with a detectable
  copy under both rules.
- **Homopolymer run-length variants** (`align/realign.py`): a site that differs from the oligo
  only by the length of one single-base run is aligned as a bulge with the 3' end intact and
  labelled, instead of being shown as 3'-end mismatches (live: NG-R's poly-A/T site).
- **Several reference amplicons in the variant analysis**: further references are tried where
  the first finds nothing; the region store stays keyed by the first reference, so stored
  regions are kept, and 'not found' entries are rechecked once when a reference is added.
- **Settings per assay** (`models.py`, `config.py`, CLI, report): an optional `settings:` section
  in the assay file, in config.yaml's structure, applied over the defaults and any `--config`
  file, so every assay-specific choice (annealing temperature, background taxa, variant source,
  Nucleotide filter, thresholds) lives with its assay and one file is enough per run. `ncbi` and
  `report` stay lab-wide and are rejected there with a clear message. The report lists the
  assay's own settings; `validate` names them. Both examples carry their settings (N1:
  `blast_partitioned` with the genome-length filter; N. gonorrhoeae: `datasets` and
  N. meningitidis for exclusivity).

- **Assay template** (`examples/assay_template.yaml`, written by `init`): compact, as the user
  preferred (one line per oligo, a short `settings:` with only what differs), followed by a
  commented reference of every other option with its default, to copy in when needed. Tests
  check that the reference reproduces the built-in defaults exactly and misses no option. The
  N. gonorrhoeae example uses the same compact layout. Settings sections left with only comments
  read as empty.

### Fixed
- **A genome download cut off mid-transfer crashed the run** (`ncbi/http.py`,
  `variants/datasets.py`): after hours of NCBI Datasets downloads, one response ended
  prematurely and the unhandled error ended the run. Such responses are now retried with backoff
  like other network errors; if they keep failing, that batch is counted as a failed download and
  retried on the next run. A damaged zip member is handled the same way.
- **Intended-target check with named oligos**: it parsed query labels, so an assay with named
  oligos was reported as having no perfect hit for forward, probe and reverse. It now counts per
  oligo name and flags a role only when none of its oligos has a perfect hit (found live on the
  N. gonorrhoeae two-probe run). Exhaustive inclusivity now says "assessed", not "sampled".

### Changed
- Records written by earlier versions store the assay in the old form, so the first run after
  upgrading reports "The assay definition or configuration changed" once, although nothing did.

## [1.2.0] - 2026-09-24

Report readability: grouped off-target variants and links to NCBI.

### Changed
- **"Closest off-target sites" groups identical binding variants** (`specificity/variants.py`,
  report, workbook): instead of a long list of near-identical sites, one row per oligo and exact
  alignment (the same way the target variants are lumped), with the number of sites and records,
  the tiers, and the organisms with their site counts, closest first. Every single site stays in
  `hits.tsv` and the workbook's "Off-target sites" sheet; a new "Off-target variants" sheet holds
  the grouped rows. Verdicts are unchanged.
- **Accessions and taxonomy IDs link to NCBI** (`report/ncbi_links.py`): every versioned
  accession in the HTML report (tables, example lists, rationale lines, notes) opens its NCBI
  page -- Nucleotide records at `/nucleotide/` (`/nuccore/` sits behind a reCAPTCHA browser
  check that looped endlessly), genome assemblies at `/datasets/genome/` -- and
  taxonomy IDs open the Taxonomy Browser (URL forms checked live). Workbook cells holding one
  accession, and "Taxonomy ID" columns, are hyperlinks too. Links load nothing until clicked, so
  the report stays self-contained; RIDs are not linked (a RID is only stable for about 36 hours; docs/ARCHITECTURE.md).

## [1.1.1] - 2026-09-24

### Fixed
- **A region wholly hidden by N was reported as 'not found'** (`variants/locate.py`,
  `variants/exhaustive.py`, `variants/partitioned.py`): low-coverage genomes can read N over the
  amplicon and far beyond it, leaving no real base for the N-tolerant seeds (live: OZ558241.1
  and nine similar SARS-CoV-2 records, 1,144 N over the N1 region). The reference sequence on
  each side of the amplicon (1,000 nt from the assay's `target.accession`, fetched only when a
  record is not found, cached next to the region store) now places the region; if it is mostly
  N there, the record counts as hidden by N. 'Not found' entries stored by v1.1.0 are scanned
  once more; the report's 'not found' and 'hidden by N' notes say how this is decided.

## [1.1.0] - 2026-09-23

Exhaustive variant analysis of the intended target, replacing the saturated target-tier BLAST
hit list as the source of the variant summary and inclusivity.

### Added
- **Exhaustive variant analysis from every genome assembly** (`variants/`, v1.1.0): the variant
  summary and inclusivity are now built from all genome assemblies of the target in NCBI Datasets
  (complete and draft; current, not atypical, one copy per GenBank/RefSeq pair), not from the
  target tier's BLAST hits, which are biased toward perfect matches whenever the hit list is full
  and miss draft (WGS) bacterial genomes entirely. Genomes are downloaded in batches, scanned for
  the reference amplicon with exact seeds along the whole amplicon (both strands), and discarded;
  only the region plus flanks is stored, so runs resume and later runs only process new
  assemblies. Up to `variants.max_assemblies_per_run` (20,000) new assemblies per run, newest
  first; the report shows coverage per release year (listed vs assessed), contig breaks, genomes
  without the region (listed) and multi-copy genomes, and each variant's first and last release
  date. New `variants` config section and `ncbi.datasets_url` / `ncbi.datasets_batch_size`;
  `variants.source: blast_hits` keeps the previous behaviour. New `Variant coverage` xlsx sheet.
  Endpoints from NCBI's published Datasets OpenAPI spec, behaviour checked live with
  `scripts/probe_variant_sources.py`.
- **Plasmid-borne targets: "region not found" split in two** (`variants/`): a genome assembly
  without the target region either holds no plasmid sequence at all (common; many assemblies are
  chromosome only, and that says nothing about the strain) or holds plasmid sequence but not the
  region, which may be a deletion the assay would miss (as with the Swedish nvCT variant). When
  the region is found on plasmid sequences, the report, the xlsx coverage sheet, the inclusivity
  rationale and the overall rationale now count and list the second group separately. Plasmid
  sequences are recognised by "plasmid" in their FASTA description; examples are shown in the
  report so the rule can be checked. "Not found" entries stored before this change are scanned
  again automatically. Found live: C. trachomatis cryptic-plasmid assay, 281 of 357 assemblies
  without the region. Every entry stored without plasmid information (found or not) is scanned
  again once, so the target's own location is known.
- **Exhaustive inclusivity explains its gap**: columns read 'Assemblies' / 'With region', and the
  rationale states how many assemblies are not counted because the region was not found or was
  cut by a contig end (live: 2021, 154 assemblies, none with the region).
- **Variant tables describe the match in words**: "perfect match", or the number of mismatches and
  gaps and whether the primer's 3' end is intact, in place of the off-target "critical/warning"
  levels (which read as a problem for the target). The fragment table shows mismatches per oligo;
  the xlsx sheets get a "Matching 3' nt" column.
- **Inclusivity title** says "all genome assemblies" instead of "sampled" when it is built from
  every assembly.
- **Partitioned BLAST variant source** (`variants.source: blast_partitioned`,
  `variants/partitioned.py`): for targets without genome assemblies (viruses, single-gene
  records), every NCBI Nucleotide record of the target is BLASTed with the reference amplicon in
  lists of up to 100 accessions, so no search can fill its hit list; hits outside each list are
  ignored and partial hits are completed from the record. Newest publication year first, at most
  `blast_max_records_per_run` (2,000) records per run, resumable; optional
  `variants.nucleotide_query` narrows the record list. Same variant tables, coverage, inclusivity
  and history as the assembly source. The search plan states that the amplicon is sent to BLAST.
  Records BLAST does not hit are fetched and scanned directly before being called "not found"
  (found live: all 300 of the newest SARS-CoV-2 records had no BLAST hit, most likely because they
  were not yet in the BLAST database); the report counts records found this way. The variant
  section now also appears, with its coverage, when no oligo site could be assessed.
  Records up to `direct_scan_max_length` (200,000 bases) are now fetched and scanned directly
  without any BLAST search (live: BLAST found none of the 286 newest SARS-CoV-2 genomes that the
  direct scan found); BLAST is used only for longer records.
- **Regions hidden by N are reported as masked** (both sources): N-tolerant seeds find a region
  that low-coverage sequencing turned partly into N, and an oligo site that reads N is no longer
  counted as a match. Masked genomes/records are listed in the coverage table and left out of the
  variant tables and inclusivity.
- **Oligo windows are clamped to the stored region** instead of dropping a site whose padding
  runs past the region's end (a full-length BLAST region has no flanks; an assembly region close
  to a contig end is now assessed instead of being counted as a contig break).
- **History lists new oligo sequence variants** (`history/diff.py`): each run compares its
  variant tables with the previous run's, per oligo. A variant not seen before is listed as
  "emerging" when its first assembly was released after the previous run, or "newly assessed"
  when it sits in an older assembly this run assessed for the first time; variants no longer
  seen are listed too. A new variant with a primer 3'-end mismatch or 2+ mismatches/gaps makes the
  history section WARN. Runs with different variant sources (datasets vs blast_hits) are not
  compared, and the report says so.
- **Report states when human background was not searched** (`pipeline.py`, `search/planner.py`):
  setting `search.background_taxids: []` (e.g. to skip the slow, roughly hour-long human search)
  used to drop the background tier silently. The search plan now warns when human (taxid 9606) is
  not in `background_taxids`, and a full run whose searches (other than the target tier) did not
  cover 9606 adds a "Human background: ... not evaluated" line to the overall rationale and a note
  to the specificity section. The verdict itself is unchanged.

### Fixed
- **Nucleotide-record wording and history noise**: with `variants.source: blast_partitioned` the
  inclusivity title, column, gap note, history table and xlsx coverage sheet say "records" and
  "record end" instead of "assemblies" and "contig end"; history no longer lists an inclusivity
  line whose rounded percentage is unchanged (e.g. only more records assessed).
- **Variant summary and inclusivity did not say that a full hit list favours perfect matches**
  (`specificity/variants.py`, `inclusivity/aggregate.py`, report): found live on CDC N1, where all
  5000 target hits per oligo were perfect matches (about 9 million SARS-CoV-2 records; BLAST lists
  the best-scoring first). When the target hit list is full, the variant section, the xlsx Summary
  sheet and the inclusivity rationale now state that the hits are biased toward perfect matches and
  the percentages are not prevalence. The fragment table's exclusion note explains that each
  oligo's hits are then a separate selection of records. A single record in thousands shows as
  "<0.1%" instead of "0.0%" (xlsx: two decimals).
- **Probe 3' end was underlined like a primer's** (report): a hydrolysis probe is not extended, so
  only the primers' last five nucleotides are underlined now.
- **Variant summary was always empty on a real run** (`specificity/variants.py`, `cli.py`,
  `pipeline.py`): it filtered the specificity sites for the target tier, but the specificity
  assessment only builds sites for the off-target tiers, so the section (and the "Oligo variants"
  and "Fragment variants" sheets) never appeared. Found in the first live report. New
  `assess_target_sites` assesses every target-tier hit (partial hits fetched and re-aligned, the
  closest site per record and oligo), passed to `evaluate()` separately so it never touches the
  off-target verdict. The whole-fragment table now groups the three oligos per record instead of
  per predicted product, so a primer with a 3'-end mismatch still appears. The report's scope
  note states the hit-list cap.
- **Stale "planned for v0.4.0" texts** (`specificity/findings.py`, `report.html.j2`): the
  specificity scope said hits from the clinical organism list were "not included yet", even when
  the exclusivity tier had just been assessed. It now lists the tiers assessed and any configured
  off-target tier that was not searched in the run. The Methods row on the taxon restriction check
  no longer promises a lineage-based check; it says the counts compare exact taxon IDs only.
- **Inclusivity silently skipped years it could not sample** (`inclusivity/aggregate.py`): a year
  with records at NCBI but none among the target tier's BLAST hits (found live: SARS-CoV-2, 2020,
  47,129 records, 0 sampled) was left out of the verdict without a word, under "Every assessed
  year is at or above the threshold". The rationale now names each such year, its record count and
  the oligos affected, as not assessed. The verdict is unchanged.
- **Exclusivity table undercounted hits on finely-split taxa** (`taxonomy/exclusivity.py`):
  `ExclusivityRow.n_sites` grouped hits by exact taxid equality against the organism-list entry's
  own resolved taxid. A BLAST hit's own `taxid` is whatever specific NCBI Taxonomy record the
  matched sequence is filed under, which for organisms with strain-level splitting (found live:
  Influenza A -- roughly 10% of hits under a species-restricted search carried a distinct, more
  specific descendant taxid, e.g. a named strain) is more specific than the species-level (or
  higher) taxid an organism-list name resolves to, so those hits were silently missing from their
  organism's row and count -- while the overall exclusivity tier verdict (which counts every
  exclusivity-tier hit directly, not grouped by row) was never wrong. Now groups by species name
  when known (`taxonomy.resolve.fetch_lineages`, reusing the same lineage lookup the taxonomy
  breakdown already makes -- no new NCBI calls), falling back to the exact taxid exactly as
  before for anything the lineage lookup doesn't cover, never guessing a match that wasn't
  actually looked up. Found from a fresh live smoke test run (2026-09-23) whose new Influenza A
  restriction check (replacing the old ad-hoc human-background check) exposed the exact-taxid
  vs. taxonomic-subtree discrepancy that a SARS-CoV-2/human-only check would never have surfaced.

### Added
- **Variant summary report** (`specificity/variants.py`): a new report section, requested after
  comparing the tool against a lab's own pre-existing manual spreadsheet workflow for the same
  kind of assessment. Lumps the target tier's own hits into unique sequence variants -- one row
  per distinct alignment, with a count and a percentage of the measured total -- per oligo
  (forward/probe/reverse) and, new relative to that manual spreadsheet, for the whole fragment
  (forward + probe + reverse considered together on the same record). Only sites with a real,
  fully observed alignment (`blast_full`/`realigned`) are counted; `blast_partial_worst_case`
  sites are excluded and the excluded count is reported, never silently folded in as if measured.
  Reuses evidence the specificity assessment already scored (like `taxonomy/rollup.py`'s
  species/genus/family aggregation) -- no new NCBI calls, and no verdict of its own. New "Variant
  summary" report.html section and "Oligo variants"/"Fragment variants" xlsx sheets.
- **Per-assay exclusivity panels**: `Assay.exclusivity_organisms`, a new optional field in
  `assay.yaml`, lets one assay carry its own exclusivity organism list instead of always using the
  single global/packaged one -- requested because a global panel applied to every assay doesn't
  reflect that different assays have different real near neighbours. New `organisms.source`
  config setting (`"assay"`, the default, prefers the assay's own list when it defines one and
  falls back to the global list otherwise so existing assays keep working unchanged; `"global"`
  always uses the global list regardless of what the assay defines) decides which list a run
  actually uses. `ExclusivityResult.source` and `results.xlsx`'s Summary sheet record which one
  was used, and `report.html`'s Exclusivity section states it explicitly, so this is never
  silently ambiguous after the fact.

## [1.0.0] - 2026-09-22

Run history and a yearly diff report, and a Docker image.

**Live validation (2026-09-22):** the Docker image was built and run by the user on their own
hardware (build, `--version`, `--help`, `init`, `run --qc-only`, and a full network run against
real NCBI all confirmed working). That first full run surfaced a real bug -- the exclusivity tier
had no exclusion for the assay's own target taxid, so a respiratory-panel organism list that also
lists the assay's own target (e.g. SARS-CoV-2) reported the assay's own perfect match as an
off-target FAIL -- fixed, then re-verified live on the same assay: predicted off-target products
dropped from 500 to 0, and the new history/diff feature correctly attributed the change to the
fix (6028 sites and 500 products "no longer found"). This is also the first live confirmation of
history/diff itself, across that same two-run pair. See `docs/ARCHITECTURE.md` and
`docs/PROGRESS.md` for the full account.

### Added
- **Run history and diff** (SPEC.md step 11): every full `run` now finds the most recently
  generated previous run for the same assay (`results/<assay.slug>/*/results.json`, sorted by each
  record's own `generated_at` -- no separate index or database) and diffs the current evaluation
  against it. `history/store.py` locates the previous run; `history/diff.py` compares: per-section
  verdict changes, off-target sites and predicted products that are new or have disappeared
  (matched across runs by accession and position, not by the run-local site ID), and inclusivity
  regressions per oligo/year (including newly-observed mismatch positions). New `history` field on
  `results.json`, a "Changes since the previous run" report section, and a "History" xlsx sheet.
  Like every other section, missing evidence is never a PASS: a first run for an assay has nothing
  to compare against, so it is honestly `INCOMPLETE`, not skipped -- confirmed with the user before
  implementing, since it means a brand-new assay's first run can never itself reach overall `PASS`.
  From the second run onward it is a real `PASS` (nothing concerning changed) or `WARN` (a section
  regressed, a new critical/warning site or product appeared, or inclusivity regressed); it never
  fails a run by itself, since a regression severe enough to fail already fails the specific section
  it belongs to.
- **Dockerfile**: a small multi-stage image (no local BLAST database, just the CLI and its Python
  dependencies), `.dockerignore`, and a Docker section in the README with build/run instructions
  (including the `--user "$(id -u):$(id -g)"` needed for a bind-mounted volume the image's default
  non-root user does not own -- see Known limitations). Built and run successfully by the user.
- 16 new tests: `tests/test_history.py`'s natural-key matching and first-run-INCOMPLETE unit tests,
  `tests/test_run_full.py`'s full two-run CLI end-to-end scenario, and (once the exclusivity/target
  bug below was found) regression tests for it in `tests/test_exclusivity.py` and
  `tests/test_run_full.py`. 311 tests total (up from 295); `ruff check` clean.

### Changed
- `pipeline.PLANNED_SECTIONS` removed: "history" was its only remaining entry and is now a real,
  implemented section like every other one.
- `report.html`'s "Not yet evaluated" section now lists sections that were genuinely skipped or not
  implemented (`state != "evaluated"`), not sections with a `None` verdict -- a section that *was*
  evaluated but concluded `INCOMPLETE` (missing evidence) is no longer miscounted as "not yet
  evaluated". The "oligo sequences were/were not sent to NCBI" disclosure, previously shown only
  inside that (sometimes now-empty) block, is now always shown.

### Fixed
- `.gitignore` had a stale, unscoped `history/` rule (from early scaffolding, apparently intended
  for a since-abandoned separate run-history output directory that this phase's "history as files"
  design never needed) that was silently ignoring the entire new `src/qpcr_assay_check/history/`
  source package. Found and fixed before the first commit of this phase; nothing was ever lost, but
  it would have quietly excluded the whole feature from version control.
- **The exclusivity tier had no exclusion for the assay's own target taxid**, found by the user's
  first full live `run` through Docker: the packaged organism list includes "Severe acute
  respiratory syndrome coronavirus 2" (reasonable for a respiratory panel), which is also the CDC
  N1 example's own target. Without an exclusion, the exclusivity tier's search could only ever find
  the assay's own perfect, intended match against itself, and reported every one of those matches
  as a critical off-target site or a "likely detected" predicted product -- 4025 critical primer
  sites, 2000 critical probe sites and 343 "likely detected" products, all at 0 mismatches, which
  alone flipped the overall verdict to a misleading `FAIL`. Fixed: `search/execute.py` now filters
  `assay.target.taxid` out of the exclusivity search's taxids; the organism-list row for it is
  still shown (never silently dropped), flagged via the new `ExclusivityRow.is_target`, with no
  site/amplicon evidence populated for it even defensively. See `docs/ARCHITECTURE.md`.

### Known limitations
- **Docker's default user is non-root (uid 1000)**: a bind-mounted host directory it does not own
  is not writable from inside the container without `--user "$(id -u):$(id -g)"` on `docker run`
  (or a `chown` of the host directory to uid 1000 beforehand); documented in the README. The image
  itself could not be built in the sandbox this was developed in (no route to Docker Hub through
  its outbound proxy, confirmed with both `docker pull` and `docker build`), so this was found and
  fixed only once the user built and ran the image themselves (2026-09-22). A full network run
  against real NCBI, through the container, was also confirmed by the user and is what surfaced
  the exclusivity/target bug fixed above -- see `docs/ARCHITECTURE.md`.
- The exclusivity/target fix has been re-checked against live NCBI data by re-running the same
  assay: predicted off-target products dropped from 500 to 0, and the history/diff section
  correctly attributed the change (6028 sites and 500 products "no longer found") to the fix. The
  run's overall verdict is still `FAIL`, now for a real reason (human-genome primer homology, a
  known characteristic of this published assay) -- see `docs/ARCHITECTURE.md`.
- **History/diff has been checked against one real two-run pair** (immediately above), stronger
  than the constructed test world alone, though still only one assay. Its natural-key matching
  operates entirely on this tool's own already-verified output (no new NCBI behaviour involved),
  so no live smoke-test step was needed.
- **The previous run is found by assay slug** (derived from the assay name), not by assay content:
  renaming an assay starts its history over, even if the oligos did not change.
- A regression that shows up in history's diff already made the specific section (specificity,
  exclusivity, inclusivity) fail or warn on its own; history's own verdict only ever reaches WARN
  (flagging that something changed, worth a look), never FAIL, to avoid double-counting the same
  evidence into the overall verdict twice.

## [0.4.0] - 2026-09-22

Phases 4a and 4b: taxonomy resolution, the clinical organism list, a real exclusivity tier
and report, and inclusivity (a year-by-year trend of how well the oligos still match the intended
target).

**Live validation (2026-09-22, `scripts/smoke_test.py` steps `03b`/`03c`):** taxonomy lineage
parsing matched real output for all 5 sampled organisms; 38 of the 40 packaged organism-list names
resolved through the real exclusivity-resolution path (2 did not: see Known limitations). Entrez
queries with up to 100 taxids were accepted. One important negative result, which shaped phase 4b's
design: **combining `ENTREZ_QUERY` taxon restriction with a `[PDAT]` date filter in one BLAST call
does not reliably restrict by date** (4 of 20 checked hit accessions fell outside the requested
window), ruling out this project's originally planned inclusivity design (see
`docs/ARCHITECTURE.md`).

**Further live validation (2026-09-22, `scripts/smoke_test.py` step `08b`):** the renamed organism
`Mycoplasmoides pneumoniae` now resolves live (39 of 40 packaged names resolve; only
`Mycobacterium chelonae` remains unresolved). Phase 4b's own new E-utility usage was also checked:
`Eutils.esummary()`'s JSON shape matched a real response, the nuccore ESummary docsum's date field
is `createdate` (confirmed by extracting the correct year for two real records), and NCBI does key
the result by resolved UID rather than by the input accession (confirmed directly) -- `fetch_years()`
correctly recovers the right years despite this. A bug was found and fixed in the smoke-test
script's own (separate, redundant) findings computation, which had naively assumed the response was
keyed by accession; the shipped `inclusivity/dates.py` code was already correct. See
`docs/ARCHITECTURE.md` for detail.

### Added
- `taxonomy/resolve.py`: resolves organism names to NCBI taxonomy IDs via Entrez Taxonomy
  (`[Scientific Name]`, then `[All Names]` for synonyms), cached; exactly one UID is a resolution,
  more than one is flagged ambiguous, none is unresolved -- never guessed. Also fetches and parses
  taxonomy lineages (species/genus/family), cached per taxid.
- `data/clinical_organisms.yaml`: a small, hand-picked, **non-authoritative starting point** organism
  list (sexually transmitted pathogens, atypical pneumonia bacteria, *M. tuberculosis* complex and
  other mycobacteria, common respiratory/other viruses, human background), grouped by category;
  override with your own file via the new `organisms.list_file` config key.
- `run`'s full pipeline now resolves the organism list and searches it as a real **exclusivity**
  tier, reusing the same specificity assessment as every other off-target tier (no parallel
  implementation). `taxonomy/exclusivity.py` builds SPEC.md step 8's own view over that evidence:
  one row per organism-list entry -- including zero-hit organisms and names that did not resolve --
  plus a tier-scoped verdict. A tier that could not be searched at all (nothing resolved) is
  INCOMPLETE, never a silent PASS.
- `taxonomy/rollup.py`: aggregates every off-target site (all tiers, not only exclusivity) by
  species/genus/family from cached lineages -- SPEC.md step 6, generalised beyond exclusivity. A
  lineage-fetch failure degrades this to empty rather than failing the whole evaluation.
- `report.html`, `results.xlsx` and `results.json` gained Exclusivity and Taxonomy-breakdown
  sections/sheets/fields.
- `scripts/smoke_test.py` steps `03b` (lineage parsing, the `Mycoplasma pneumoniae` synonym
  fallback through the real `resolve_name` function) and `03c` (the actual exclusivity-tier
  resolution path against the packaged organism list) -- now run live, see above.
- **Inclusivity** (SPEC.md step 9, phase 4b): a year-by-year trend of how well the oligos still
  match the intended target. Reuses the "target" tier search every run already makes (no separate,
  date-restricted BLAST search -- see `docs/ARCHITECTURE.md` for why that design was ruled out) and
  buckets its hits into years afterwards via a new `Eutils.esummary()` client method plus
  `inclusivity/dates.py`. Each year: a deterministic, evenly spread sample (capped by the new
  `inclusivity.sample_per_window` config key) is re-aligned over the full oligo length and scored
  for perfect/1-mismatch/2+-mismatch/3'-mismatch counts and a per-position mismatch profile;
  population size per year comes from an independent ESearch count, reported next to (never instead
  of) the sample size. A target tier that was never searched, or a year with no dated hits, is
  INCOMPLETE for that scope rather than a silent PASS. New `inclusivity.*` config section
  (`lookback_years`, `sample_per_window`, `warn_below_percent`, `fail_below_percent`), `report.html`
  section, `results.xlsx` sheet, and `results.json` field.
- `scripts/smoke_test.py` step `08b_esummary_inclusivity_dates`: checks the real nuccore ESummary
  docsum date field name(s) and the accession re-indexing logic live -- now run, see above.
- 15 new tests for phase 4b (ESummary date extraction/re-indexing, inclusivity site assessment,
  end-to-end date-bucketing/sampling/verdict aggregation, one full CLI end-to-end scenario with a
  dated target-tier hit). 295 tests total (250 before phase 4a, 280 after phase 4a, 295 after
  phase 4b); `ruff check`/`ruff format --check` clean.

### Changed
- README's privacy note: organism-list *names* (never the oligo sequences) are now sent to Entrez
  Taxonomy automatically, before the send-oligos confirmation, since they are not proprietary.
- `specificity.off_target_tiers` default now includes `exclusivity`.
- `run`'s full pipeline now always keeps the "target" tier's own search results (previously
  discarded once specificity had used them), since inclusivity needs them too.

### Fixed
- `data/clinical_organisms.yaml`: "Mycoplasma pneumoniae" does not resolve live, and (unlike the
  hypothesis in the first draft) the `[All Names]` synonym fallback does not catch its 2018 genus
  rename either. Renamed the entry to "Mycoplasmoides pneumoniae" directly; confirmed live in a
  later run in this same release (see above): it resolves.
- `scripts/smoke_test.py` step `08b`'s own findings computation indexed ESummary's UID-keyed
  response by accession directly, silently producing empty findings even though the shipped
  `inclusivity/dates.py` code (which re-indexes correctly) was unaffected. Fixed, and the
  constructed test fakes (`tests/world.py`, `tests/test_smoke_script.py`) were tightened to use a
  UID that deliberately differs from the accession, so this class of bug is now caught by the test
  suite, not only by a live run.

### Known limitations
- The packaged organism list is a small sample, not a claim of completeness for any assay; every
  laboratory must review and edit it (or supply its own file) before relying on the exclusivity
  report. Checked live: 39 of 40 packaged names resolve; "Mycobacterium chelonae" currently does
  not (cause unknown).
- Organism-name resolution can silently regress after an NCBI Taxonomy update (a name that used to
  resolve stops resolving, as apparently happened for "Mycoplasma pneumoniae"); the `[All Names]`
  synonym fallback does not catch every rename. Review `results.json`'s `exclusivity.unresolved`
  after every run, not just when first setting up an organism list.
- **Inclusivity's originally planned design (SPEC.md step 7) does not work as specified**: combining
  `ENTREZ_QUERY` taxon restriction with a `[PDAT]` date filter in one BLAST call does not reliably
  restrict by date (checked live: 4 of 20 checked hit accessions fell outside the requested window).
  Implemented instead: reuse the target tier's own search and bucket by date afterwards via
  ESummary (see `docs/ARCHITECTURE.md`), now itself checked live for the common case (a record with
  a `createdate` field).
- **Inclusivity's yearly sample is not a controlled random sample of the population**: it comes from
  whatever the target-tier BLAST search's own hit list (capped by `search.hitlist_size`) returned
  for that year, so a well-sequenced target can under- or over-represent some years depending on
  BLAST's own ranking. Reported honestly: `population_size` (an independent ESearch count) is always
  shown next to `sample_size`, and this limitation is stated on every `InclusivityResult`.
- **Inclusivity's ESummary-based date lookup has not been checked live yet** (the real nuccore
  docsum date field name, and the accession re-indexing logic for more than one accession at once
  are both taken from documentation/memory or checked only against the constructed test world).
  `scripts/smoke_test.py` step `08b_esummary_inclusivity_dates` checks this; run it before trusting
  inclusivity's year attribution.

## [0.3.0] - 2026-09-21

Full-length re-alignment, amplicon pairing and a real specificity verdict.

**Live validation (2026-09-21, `scripts/validate_assessment.py`, CDC N1 example, background
tier):** the two pruning bounds that decide which BLAST hits can skip an `efetch` call were
checked against a sample of 80 real hits (40 that would be fetched, 40 ruled out) out of 905
relevant alignments — **0 contradictions**. A full run of this tier on this assay would make 661
`efetch` calls (905 relevant alignments, 244 ruled out without fetching), superseding the earlier
unverified "about 1,500" estimate. This is a sample check, not exhaustive proof, and covers one
assay's background tier; re-run it after any change to the alignment or pruning logic.

### Added
- `run` (without `--qc-only`) now performs the full pipeline by default: tiered remote BLAST search,
  full-length re-alignment of every relevant hit, amplicon prediction, and a genuine
  PASS/WARN/FAIL specificity verdict — not just `INCOMPLETE`. The overall verdict still ends
  `INCOMPLETE` until exclusivity, inclusivity and run history exist (v0.4.0/v1.0.0).
- `align/realign.py`: an affine-gap semi-global aligner (own implementation, no new dependency) for
  fitting a whole oligo into a fetched subject window.
- `specificity/`: turns BLAST hits into full-length binding sites and predicted products.
  - Three site sources, most to least certain: `blast_full` (BLAST's own alignment already spans
    the oligo), `realigned` (a fetched window re-aligned in full), `blast_partial_worst_case` (not
    re-aligned — provably cannot reach a reportable level, or the fetch failed — assumed to match
    as well as BLAST's own scoring allows, the risk-conservative choice).
  - Two BLAST-scoring-derived bounds decide which partial hits can be skipped without an `efetch`
    call: a mismatch lower bound and a clean-3'-nt cap. Checked against a live sample of real hits
    with `scripts/validate_assessment.py`: 0 contradictions (see above).
  - Forward/reverse hits on the same accession, facing each other within `specificity.max_amplicon_size`,
    are paired into predicted products and classified likely detected / amplified but not detected /
    primer-only, depending on whether the probe also binds; genomic-DNA products are flagged for
    RNA assays in eukaryotic targets.
  - Duplex Tm/ΔG for a mismatched site, verified against primer3 directly (a 3'-terminal mismatch is
    treated as an unpaired overhang: 61.6 vs 61.2 °C); priming risk is judged from mismatch
    positions and clean-3'-nt count, never from Tm alone.
  - A target tier without a perfect full-length hit for every oligo is a WARN: the assay's own
    positive control is missing.
  - Saturation, the `specificity.max_sites_per_query` cap and a failed window fetch all make the
    result INCOMPLETE, never a silent PASS.
- `report.html`, `results.xlsx` and the new `hits.tsv` (one row per assessed site, with alignments,
  mismatch positions and duplex Tm/ΔG) now cover specificity and predicted products.
- `scripts/validate_assessment.py`: samples real BLAST hits of one tier, re-aligns them over the
  full oligo (including hits the assessment would skip), and reports every case where reality
  contradicts a pruning bound, plus the number of `efetch` calls a real run makes.
- Real minus-strand NCBI hit data as a test fixture (`tests/fixtures/real_hits_strands.json`):
  confirms that for a Minus hit `hit_from > hit_to`, `query_strand` is always `Plus`, and `hseq` is
  written in the oligo's own orientation.
- A constructed end-to-end test world (`tests/world.py`) with a real-BLAST-behaviour guard: a hit
  cannot leave an unaligned flank where any prefix (read outward from the alignment boundary) would
  have scored positive under BLAST's own match(+1)/mismatch(-3) scoring, because BLAST would then
  have extended the alignment over it.
- 250 tests (up from 160); `ruff check` and `ruff format --check` clean.

### Changed
- README's privacy note: a full `run` (not only `search`) now sends oligo sequences to NCBI, and
  also sends hit accessions to E-utilities to fetch sequence windows.
- `results.xlsx` gained "Off-target sites", "Predicted products" and "Findings" sheets.

### Fixed
- An earlier deleted `offtarget/` package name is retired for good; the current implementation is
  `align/` + `specificity/`. (Internal only — never released.)

### Known limitations
- The pruning bounds were checked live on one assay's background tier, on a sample of 80 of 905
  relevant alignments (see above), not exhaustively and not on the near-neighbour or target tiers;
  re-run `scripts/validate_assessment.py` (a different `--tier`, a larger `--sample`) periodically
  and whenever the alignment or pruning logic changes.
- Amplicon pairing only expands the primary record of a BLAST hit group; sequences merged into one
  hit by core_nt (observed: up to ~39 descriptions per hit) are not, so a product on a merged record
  can be missed.
- Specificity covers only the tiers actually searched (intended target, near neighbours,
  background); the clinical organism list, inclusivity and history arrive in v0.4.0/v1.0.0.

## [0.2.1] - 2026-09-21

Fixes from the first live run of `scripts/smoke_test.py` (results reviewed 2026-09-21).

### Security / privacy
- **Fixed: the e-mail address could appear in logs and error messages.** HTTP-library errors
  quote the request URL, in which the address is URL-encoded (`%40`); the old redaction only
  matched the plain address, so it leaked into a log line during a transient DNS failure. Redaction
  now masks the `email=` and `api_key=` parameters whatever the encoding, and also every encoded
  form of the address and key. If you ran v0.2.0, check your saved logs for `email=`.

### Verified against the live NCBI servers (first run, one assay)
- The BLAST URL API accepted the configured parameters, and the real `JSON2_S` report parsed
  without changes. Details in `docs/ARCHITECTURE.md`.
- The CDC N1 oligos match NC_045512.2 exactly (72 bp product, positions 28287-28358).

### Fixed
- E-utilities requests were spaced at NCBI's documented limit and still drew HTTP 429 (recovered by
  retry); they are now spaced at about 2 requests/s without an API key and 6-7 with one.
- The parser no longer falls back to matching queries by position. Real reports number queries
  with a global counter (`Query_1830923`), so position was never usable; titles are always
  echoed.
- `search.json` restriction summaries include `fraction_in_requested`; documented that
  `ENTREZ_QUERY` filters on the record's organism index (1 of 3,715 human hits was a "synthetic
  construct" carrying a human source feature): effective, not airtight.
- A saturated hit list in the intended-target tier is now informational (a note, exit code 0): a
  well-sequenced target always fills the list with perfect hits. Saturation elsewhere still warns.
- Default `ncbi.max_wait_minutes` raised from 120 to 240: a human-restricted `core_nt` search took
  61 minutes.
- Poll log lines show the minutes since submission; the runner's clock is resolved at call time.

### Added
- The example assay now ships its verified 72 bp `reference_amplicon` (fetched from the record).
- Real NCBI hit objects as test fixtures (`tests/fixtures/real_hit_*.json`).

### Changed (smoke test only)
- The report is written after every step, so it exists even if the run is interrupted.
- `--max-wait-minutes` (default 30) makes a stuck search fail its step without blocking the rest.
- The human search is opt-in (`--human`); `--probe-databases` tries alternative databases.
- Restriction is judged as "effective" (at least 99 % of hit taxa inside the requested subtree,
  lineages fetched from Entrez Taxonomy) instead of an all-or-nothing test.
- An influenza A restriction check replaces the human negative control; the heavy genomes (human,
  mouse) are kept out of the multi-taxa list test.

## [0.2.0] - 2026-09-21

Remote BLAST backend. **The client is tested against a simulated NCBI only; the live smoke test
(`scripts/smoke_test.py`) has not been run yet.**

### Added
- `qpcr-assay-check search`: tiered, taxon-restricted BLAST searches (intended target, near
  neighbours and exclusion taxa, background taxa) writing `hits.tsv`, `search.json`, `jobs.json`.
  `--dry-run` shows exactly what would be sent and needs no credentials; sending requires
  confirmation (`--yes` to skip).
- NCBI client: own `requests`-based BLAST URL API client (submit, poll, fetch), minimal
  E-utilities client, identification (`tool`, `email`, optional `api_key`), throttling (BLAST at
  least 10 s between requests, one poll per RID per minute, E-utilities 3 or 10 requests/s),
  exponential backoff with `Retry-After`, secrets redacted from errors.
- Resumable jobs: RIDs are persisted before polling; an interrupted run continues with the same
  command; RIDs older than the retention window and unknown RIDs are resubmitted.
- Content-addressed cache with per-kind expiry (BLAST results 7 days, so a yearly re-run never
  receives last year's answer), atomic writes, corrupt entries treated as misses.
- Parser for BLAST JSON2 reports that fails loudly on unexpected structure and never matches
  queries to oligos by guesswork.
- Relevance-based hit-list saturation detection, and a summary of what a taxon-restricted search
  actually returned.
- Search planning: degenerate oligos sent as separate variants, batches of at most 1,000 bases,
  taxon groups chunked to a configurable limit, off-peak check (US Eastern) and search-budget
  warning.
- `scripts/smoke_test.py`: checks the unverified NCBI assumptions on the real servers and verifies
  the CDC N1 oligos against the SARS-CoV-2 reference record; writes a secret-free report.
- Configuration sections `ncbi` and `search`; credentials only from `NCBI_EMAIL` / `NCBI_API_KEY`.
- 160 tests (mocked NCBI; live tests remain opt-in).

### Changed
- The inputs hash now covers the search settings and excludes operational settings (`ncbi`,
  `report`), so it differs from v0.1.0 hashes for the same assay.
- The "specificity" section of a full run is now planned for v0.3.0 (assessment needs
  re-alignment); v0.2.0 only collects hits.

### Known limitations
- `ENTREZ_QUERY` taxon restriction is outside NCBI's documented URL API and is verified only by
  the smoke test; the taxid-list size limit, the maximum `HITLIST_SIZE`, and the exact JSON2 layout
  are unverified until then. The default `max_taxids_per_search` (20) is a conservative guess.
- The restriction check counts hit taxa against the requested set; a strict lineage-based check
  arrives with taxonomy in v0.4.0.

## [0.1.0] - 2026-09-20

First release: project skeleton, input handling, oligo quality control and a report skeleton.
**No sequence is searched against any database in this version, and nothing is sent to NCBI.**

### Added
- Assay definition from a YAML file and/or command-line options, with validation and actionable
  error messages (uracil, dye names in sequences, bad accessions, unknown fields, length limits).
- IUPAC handling with degenerate expansion under a configurable cap; every variant is evaluated and
  the worst result decides each status.
- Oligo QC with primer3-py: length, GC%, Tm (SantaLucia nearest-neighbour, salt-corrected),
  G/C in the last 5 nt, informational 3'-end nearest-neighbour ΔG, homopolymer and G runs,
  hairpins, self-dimers, primer-primer and primer-probe dimers (including extendable 3'-end
  dimers), primer Tm difference, probe Tm relative to the primers, 5' G next to FAM-type reporters,
  probe G/C balance, and a Tm-reliability warning for MGB/LNA/ZEN-type probes.
- Optional `reference_amplicon`: locates the oligos, checks orientation, amplicon length and GC,
  probe position and primer/probe overlap.
- Fully documented default configuration (`data/default_config.yaml`); user files are merged over
  it and unknown keys are rejected.
- Verdict model PASS / WARN / FAIL / INCOMPLETE where missing evidence is never a PASS, and process
  exit codes (0 / 10 / 20 / 30; 64 invalid input).
- Outputs: self-contained `report.html` (Jinja2 + inline Plotly, no external requests),
  `results.json` (schema version 1), `results.xlsx`. Every record carries a timestamp, the tool
  version, a SHA-256 hash of the inputs, and the required validation/QMS statements.
- CLI: `run`, `validate`, `init`, `--version`.
- Example assay (CDC 2019-nCoV N1) with a documented verification record, and an example
  configuration override.
- Test suite (93 tests), ruff configuration, GitHub Actions workflow (ruff + pytest), `--run-live`
  marker infrastructure for future live NCBI tests.

### Known limitations
- Full runs (without `--qc-only`) end as INCOMPLETE by design, because the remote analyses do not
  exist yet.
- Structure detection depends on the evaluation temperature (see the report's limitations).
- The CI workflow has not yet run on GitHub; it is untested until the first push.
