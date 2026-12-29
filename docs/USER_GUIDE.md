# User guide

The full reference for qpcr-assay-check: installation details, every command, the assay file,
configuration, NCBI access and the complete list of limitations. The [README](../README.md) gives
the overview; release history is in [CHANGELOG.md](../CHANGELOG.md), design decisions and the NCBI
facts they rest on in [ARCHITECTURE.md](ARCHITECTURE.md), the mismatch classes in
[MISMATCH_CLASSES.md](MISMATCH_CLASSES.md).

In silico analysis **does not replace experimental validation**, and **your laboratory is
responsible for verifying this software within its own quality system** before relying on it.

## Design goals

- No local BLAST database and no database maintenance: all NCBI searching will be remote.
- One assay, once a year: thoroughness and reliability over speed.
- Filed as a record: every report carries a timestamp, tool version and a SHA-256 hash of the inputs.
- Transparent, configurable verdict logic. Thresholds in this tool are **starting points**; each
  laboratory must review them.

## Install

Requires Python 3.11 or newer.

```bash
pipx install git+https://github.com/zmeel/qpcr-assay-check.git
qpcr-assay-check --version
```

From a clone (development):

```bash
git clone https://github.com/zmeel/qpcr-assay-check.git
cd qpcr-assay-check
pip install -e ".[dev]"
pytest
```

### Docker (v1.0.0)

No local BLAST database is built or shipped: the image is just the CLI and its Python
dependencies, so it is small and needs nothing beyond network access to NCBI at run time.

```bash
git clone https://github.com/zmeel/qpcr-assay-check.git
cd qpcr-assay-check
docker build -t qpcr-assay-check .

# write a starter assay/config into a host directory (bind-mounted as /work)
mkdir -p work
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/work:/work" qpcr-assay-check init my-assay --example

# a full run: give NCBI_EMAIL (required) and NCBI_API_KEY (optional); -y skips the confirmation
# prompt, which does not work in a non-interactive `docker run` without a TTY
docker run --rm --user "$(id -u):$(id -g)" -e NCBI_EMAIL="your.name@example.org" -v "$PWD/work:/work" \
  qpcr-assay-check run my-assay/assay.yaml -o results -y
```

Everything the container writes lands under the bind-mounted `/work` directory (`results/`,
and the NCBI cache if you point `ncbi.cache_dir` there too via `--config`); nothing persists
inside the container itself. The image's own default user is non-root (uid 1000, matching neither
root nor most host users), so a bind-mounted directory created or owned by a different user on the
host will not be writable from inside the container without one of: `--user "$(id -u):$(id -g)"`
(shown above -- runs the container as your own host user instead) or pre-creating the host
directory and `chown`-ing it to uid 1000 to match the image's default user. Pass `--qc-only` for a
network-free run, or omit `-y` and run with `-it` for an interactive confirmation prompt.

Built and run end to end (2026-09-22, on a Synology NAS, Docker running as root): correct version
string, `init`, `run --qc-only`, and a full network run against real NCBI all confirmed. That first
full run also found and led to fixing a real bug (the exclusivity tier had no exclusion for the
assay's own target taxid — see Limitations below and `docs/ARCHITECTURE.md`), then confirmed fixed
on a second live run.

### Browser interface (v2.1.0)

A browser interface for one person runs in the same image. It is meant for the local network
or a VPN: do not forward its port from the internet. It has the sign-in, the dashboard (the latest
record per assay and the recent records under `work/results`) and the Assays page, the run pages and the Results pages; a Settings page follows.

```bash
# once: let the container run as the owner of work/ (not UID/GID: read-only in some shells)
echo "QAC_UID=$(id -u)" >> .env; echo "QAC_GID=$(id -g)" >> .env
# optional: another port on the NAS when 8080 is taken (the GUI is then at :8880)
echo "QAC_PORT=8880" >> .env
sh scripts/build_gui.sh   # docker compose build with the commit for the records, then up -d
# set the password once (asked twice; at least 10 characters). Only a salted scrypt hash is kept,
# with the session key, in work/gui/auth.json (mode 0600; work/ is not in git)
docker compose run --rm gui gui set-password --work /work
docker compose up -d
# open http://<nas-address>:8080 (or the QAC_PORT you chose)
```

After a `git pull`, `sh scripts/build_gui.sh` rebuilds and restarts the GUI. Every record names
the code that made it: a code fingerprint (SHA-256 over the installed package) and the commit the
image was built from. A plain `docker compose build` works too, but its records say "commit not
known". `qpcr-assay-check fingerprint` (in the container: `docker compose run --rm gui
fingerprint`) prints the installed code's fingerprint; from v2.2.0 on CHANGELOG.md lists each
release's, so a laboratory can confirm it runs a release unchanged.

**Package versions in the image:** the Docker image installs the packages of
`requirements.lock`, every one at an exact version and checked by the SHA-256 hashes of its
files, and then the tool itself without dependencies. So every image built from one commit has
the same packages, and the vulnerability check of another app on the NAS can read them. After a
change to the dependencies in `pyproject.toml`, or to take newer versions, refresh the lockfile
(needs Docker), rebuild and commit `requirements.lock`:

```bash
sh scripts/lock_requirements.sh
sh scripts/build_gui.sh
```

A build fails (`pip check`) when `pyproject.toml` asks for a package the lockfile lacks. The
lockfile does not change `pip install` or `pipx install` outside Docker: those still take the
newest versions `pyproject.toml` allows.

Without Docker: `pip install 'qpcr-assay-check[gui]'`, then
`qpcr-assay-check gui set-password --work work` and `qpcr-assay-check gui serve --work work`
(listens on 127.0.0.1:8080 unless `--host`/`--port` say otherwise).

- **Sign-in:** password only (one user). After three wrong attempts in a row, each further
  attempt from the same address waits 2, 4, 8, ... seconds (at most 5 minutes); failures are
  logged.
- **Sessions:** a signed cookie that page scripts cannot read and browsers do not send from other
  sites; it ends after 8 hours without activity (`--idle-hours`). Setting a new password ends
  every session (restart the GUI after `set-password`). Behind an HTTPS reverse proxy, add
  `--secure-cookie`.
- **No outside requests:** fonts (IBM Plex, SIL Open Font License), styles and the one small
  script ship with the package; the pages forbid loading anything from elsewhere.
- The NCBI email and API key still come only from the environment (`.env`); the GUI never shows
  or stores them.

**Assays page (G2).** Assay files live in `work/assays/`; they are the same YAML files the command
line runs. The page lists them with their state (valid or needs attention), creates a new one from
the fully commented template, copies one of the examples (`docs/examples`, mounted read-only by
`docker-compose.yml`), and uploads an assay file you already have. An upload must be UTF-8 YAML
text of at most 1 MB; it is saved as it is, under the name you type or else its own file name,
and opened in the editor, which shows anything still missing. It never replaces an existing
assay: a file with the same name is refused, so rename it or delete the old one first. The editor
has two tabs:

- **Form:** assay name, target taxon, template type, annealing temperature, the oligos (name,
  sequence; reporter, quencher and modifications for probes; add or drop one) and the exclusivity
  organisms. The file is changed in place: comments (provenance, what was checked), key order
  and layout stay as they were. A renamed oligo is renamed in loci, channels and lab evidence too.
- **YAML:** the whole file, for loci, channels, reference fragments, taxa and settings. It is
  checked as you type (Tab indents two spaces; press Esc, then Tab, to leave the field).

Beside both, the same checks as `qpcr-assay-check validate` with the configuration a run would use
(`work/config.yaml` when present, then the assay's own `settings:`), the oligo QC flags, and how the
tool reads the file (loci, channels, own settings). A file that is not valid YAML is not saved; one
with other problems is saved (work in progress) and marked. Every save keeps the previous version in
`work/assays/.history/`; **Delete** moves the file to `work/assays/.deleted/`. **Run QC only** writes
an evaluation record to `work/results/` (report.html, results.json, results.xlsx), exactly as
`qpcr-assay-check run --qc-only`, and shows the QC tables.

**Runs (G3).** **New run** lists the valid assay files. **Plan the searches** shows what a run
would send to NCBI before anything is sent: the oligo sequences and the planned BLAST searches
per tier (as `--dry-run` lists them; the exclusivity tier's organism names are resolved when the
run starts). **Confirm and queue** queues the run; the assay file is copied as confirmed, and
if it changed after the plan was shown you are asked to plan again. Runs go one at a time:
each is `qpcr-assay-check run <assay> -o work/results --yes -v` in its own process (`--yes`
stands for the confirmation given in the browser), so it writes the same record and log as
`scripts/run_assay.sh` (`work/runs/<run>.log`). Runs started outside the GUI are not known to
its queue: avoid starting both at once. A run's page shows the stages and the latest count read
from the log, with a progress bar (windows re-aligned, primer sites checked for the opposite primer,
genomes scanned in this year's batch), and the log as it grows. **Cancel**
stops a run as Ctrl-C would (then harder after 30 and 60 seconds); **Start again** queues the
same confirmed file, and a stopped or interrupted run then continues where it was: stored
genomes and finished searches are reused, unfinished searches resume. If the GUI stops during
a run, the run is marked interrupted. Exit codes 0, 10, 20 and 30 are finished runs (the review
status); 64 (assay or configuration refused) and 70 (NCBI problem) are failed runs.

**Results (G4).** Every evaluation record under `work/results`, from the GUI and from the command
line, grouped per assay; per assay all its records, newest first, with mode, tool version, review
status, inclusivity status and how many listed genomes the record had assessed. A record's page
shows its checks, its `report.html` inside the page (unchanged on disk; shown in a locked frame
that runs no scripts, with links to NCBI opening in a new tab) and its files to download
(report.html, results.json, results.xlsx, hits.tsv). Nothing else in a record folder is served.

**Settings (G5).** Change the password (the current one is asked; every other session ends at
once, also when the password is set with `gui set-password` while the GUI runs). Edit the
configuration file runs use (`--config`, by default `work/config.yaml`; when it does not exist
yet, the packaged defaults are shown): it is checked as a run loads it before it is saved, and the
previous version is kept in `work/gui/history/`. See whether `NCBI_EMAIL` and `NCBI_API_KEY` are
set (never their values). Measure the NCBI cache, the records, the run logs and the assay files
(counting stops after 5 seconds) and the free disk space; nothing is deleted from the browser.

## Quick start

```bash
# write a worked example and a fully commented default configuration
qpcr-assay-check init my-assay --example

# check the input files without running anything
qpcr-assay-check validate my-assay/assay.yaml

# oligo QC only, no network use (the status covers QC alone; exit code 10 = review)
qpcr-assay-check run my-assay/assay.yaml --qc-only -o results

# a full run: sends the oligos to NCBI, asks first (the first run is the baseline year
# for the comparison with next year's run)
qpcr-assay-check run my-assay/assay.yaml -o results

# show exactly what a full run would send, without sending anything or needing credentials
qpcr-assay-check run my-assay/assay.yaml --dry-run

# a later run: oligo design is known, so carry it over instead of evaluating it again
qpcr-assay-check run my-assay/assay.yaml -o results --skip-oligo-design
```

`--skip-oligo-design` takes the oligo design over from the newest earlier record of the assay
in the same results folder whose oligos, reference amplicons, reaction conditions and oligo limits
are the same. It is not evaluated again, but its status still counts. The report names the
record it came from, and Part B shows a notice instead of the QC tables. The workbook and
results.json still hold every check. When no such record exists, oligo design is evaluated as
usual. In the GUI this is the **Evaluate oligo design** option on the new-run page. It is
ticked by default: untick it for later runs. The plan page then says which record the oligo
design will come from. `scripts/run_assay.sh` passes the option on like any other run option.

Each run writes `results/<assay>/<run-id>/` containing:

| File | Content |
|---|---|
| `report.html` | Self-contained evaluation record (no external requests) |
| `results.json` | Machine-readable results (`schema_version` 1) |
| `results.xlsx` | Workbook: summary, inputs, QC checks, off-target variants (grouped) and every off-target site, products, sections |
| `hits.tsv` | One row per assessed off-target site: alignment, mismatches, level, duplex Tm/ΔG (full `run` only, not `--qc-only`) |

### Specificity assessment (v0.3.0)

A full `run` sends the oligos to NCBI in tiers (near neighbours and exclusion taxa, background taxa
such as human, the exclusivity list), each restricted to its taxa, with short-oligo BLAST settings
(word size 7, E-value 1000, filtering off, reward 1 / penalty -3, gap costs 5/2, database
`core_nt`). For every hit that could plausibly reach a reportable level, it fetches the subject
window (`efetch`, padded for gaps) and semi-globally re-aligns the *whole* oligo, so mismatches
past BLAST's seed are not missed. Hits that provably cannot reach even a "warning" level (from
BLAST's own scoring bound) are not fetched, to keep a background-tier run to a practical number of
`efetch` calls; `scripts/validate_assessment.py` checks that bound against real NCBI hits.
Because BLAST reports only alignments above a score set by the E-value cut-off and the size of
the search, the report states per tier and oligo the smallest score reported and how many
mismatches a site may carry and still always be found ("Reported down to"). Next to every
off-target primer site that forms no product, the tool fetches the sequence a product could span
and aligns the partner primers in it (the *check for the opposite primer*, `partner_scan_max_windows`), and it re-aligns the probes inside
every product without a reported probe site, so a partner or probe site that BLAST's cut-off
hid is still found (`specificity.partner_scan_max_windows`, default 1,000 partner windows, 0
switches it off; the products have a budget of their own, `specificity.probe_scan_max_products`,
default 1,000). Where products remain without a re-aligned probe, the report says whether "not
detected" is still bounded: every probe site that could bind (up to 2 mismatches, 1 for an MGB
probe, no gap) is always reported by the tier's searches, so its absence is evidence.

**Which tiers count.** Every tier that is searched is assessed (the target tier is a positive
control). `specificity.off_target_tiers` names the tiers a run must search before its specificity
can read No flags; a required tier that was not searched is Incomplete evidence, above Review.
To do without one deliberately, waive it with a reason, e.g. in the assay's `settings:`
`specificity: {tier_waivers: {near_neighbours: "the closest relatives are in the organism
list"}}`; the report prints the reason. Before a real search the tool checks every tier's taxa
against the target's NCBI lineage: the target itself, or a taxon inside it outside
`target.taxa`, is refused; a taxon that contains the target (a genus around a species target) is
searched with NOT the target; a taxon listed in two tiers is searched once, in the more specific
one (near neighbours, out of scope, background, organism list). Taxa are split into balanced
searches of at most `search.max_taxids_per_search`. In the near-neighbour tier
(`specificity.cautious_tiers`) a site graded at risk or indeterminate primes or binds at warning
level, a gapped probe site included.
To skip the human background search (it takes about an hour), set `search.background_taxids: []`
in a `--config` file. The search plan then warns, and the report's rationale states that
off-target binding to human DNA was not evaluated.
Forward/reverse hits on the same accession, facing each other within `specificity.max_amplicon_size`,
are paired into predicted amplicons, and classified as likely detected / amplified but not detected /
primer-only depending on whether the probe also binds. Amplicon pairing only expands the *primary*
record of a BLAST hit group; sequences merged into one hit by core_nt (see below) are not.

Behaviour worth knowing:
- **Resumable**: if a run is interrupted (network, laptop closed, timeout), run the same command
  again. The request IDs (RIDs) are saved *before* polling starts; NCBI keeps results for about 36
  hours, after which a job is resubmitted automatically. A search NCBI has kept WAITING for 90
  minutes or more (`ncbi.resubmit_after_minutes`) is submitted anew, once per run;
  `--resubmit` does that at once for every unfinished search.
- **Polite**: at least 10 s between BLAST requests, at most one poll per RID per minute, your
  e-mail and the tool name on every request, and exponential backoff on errors.
- **Saturation is judged by relevance**: a full hit list only triggers a warning (exit code 10)
  if even its weakest hit still has at least `search.relevance.min_identical_bases` identical
  bases, meaning relevant hits may have been cut off.
- **Cached at different scopes**: BLAST results are reused only for `ncbi.blast_cache_ttl_days`
  (7), so next year's run never receives this year's answer. Fetched sequence windows are cached
  without expiry, keyed on accession and coordinates, because a published record's sequence does
  not change.
- Exit codes for `run` follow the review status: 0 no flags, 10 review, 20 exceeds limit, 30
  incomplete, 64 invalid input, 70 NCBI problem (resumable).

For just the raw BLAST hits without assessment (e.g. to inspect what a search alone returns), the
lower-level `search` command still exists and writes `results/<assay>/search-<hash>/hits.tsv` and
`search.json` (different columns from the `run` output above) plus `jobs.json`. Its own exit codes:
0 done, 10 done with a saturated hit list, 64 invalid input, 70 NCBI problem (resumable).

```bash
export NCBI_EMAIL="your.name@example.org"      # required by NCBI
qpcr-assay-check search my-assay/assay.yaml --dry-run   # show exactly what would be sent
qpcr-assay-check search my-assay/assay.yaml -o results   # asks before sending anything
```

### Variant summary: every genome assembly or Nucleotide record (v1.1.0)

The **variant summary** lumps the oligo sites on the intended target into unique sequence
variants, with a count, a percentage and the first and last release date of the assemblies that
carry each one: one table per oligo (forward/probe/reverse) and one for the whole fragment
(forward + probe + reverse on the same genome). Emerging variants show up as rows whose first
release date is recent.

By default (`variants.source: datasets`) it is built from **every genome assembly of the target
in NCBI Datasets**, complete and draft: current versions, atypical assemblies excluded, one copy
per GenBank/RefSeq pair. Each genome is downloaded, scanned for the reference amplicon (exact
16-base seeds along the amplicon, so a variant with mismatches in a primer is still found through
the unchanged stretches), and deleted; only the amplicon region and 50 bases of flank on each
side are kept. The oligos are then re-aligned end to end in that region. These are counts over all
assessed assemblies, not a sample. The report states per release year how many assemblies NCBI
lists and how many were assessed, how many had the region cut by a contig end, how many did not
contain the region at all (listed, to review), and how many carry more than one copy.

- **Budget:** at most `variants.max_assemblies_per_run` (default 20,000) new assemblies per run,
  newest release year first. A species with more assemblies (e.g. *E. coli*) is completed over
  several runs; the report says "incomplete" until then. Later runs only process new assemblies.
- **Keep the cache between runs.** The extracted regions live in the NCBI cache directory. In
  Docker, point it into the mounted folder, or every run starts again from zero:

  ```yaml
  ncbi:
    cache_dir: /work/cache
  ```

- **Needs the reference amplicon:** the assay's `reference_amplicon`, or a target `accession`
  in which both primers match exactly.
- **Genome assemblies only.** Sequences submitted without an assembly (single genes, amplicons)
  are not in this collection. For such targets use `variants.source: blast_partitioned`: every
  NCBI Nucleotide record of the target is listed (ESearch, newest year first, optionally narrowed
  with `variants.nucleotide_query`, e.g. `"25000:32000[SLEN]"` for near-complete SARS-CoV-2
  genomes). Records up to `variants.direct_scan_max_length` (200,000) bases are fetched and
  scanned directly, like the genome assemblies; longer ones are found by BLASTing the reference
  amplicon against lists of 100 records at a time, so no search can fill its hit list. At most
  `variants.blast_max_records_per_run` (2,000) records per run; a target with millions of records
  is covered newest first over many runs, and the report says how far it got.
- **Inclusivity** is built from the same genomes, per release year. A second table counts the
  same genomes by the year their sample was collected (the date the submitter recorded;
  "no usable date" apart, and "not read yet" for genomes stored before this version whose date
  is read on a later listing). It is information only: the status uses the release year.
  When the exhaustive analysis
  cannot run (e.g. NCBI Datasets unreachable), the report says inclusivity was not assessed and
  why; there is no sampled fallback (removed in the overhaul, 2026-09-29).
- **Regions hidden by N** (low-coverage sequencing) are found with N-tolerant seeds and reported
  as masked, with examples; they are not counted as matches or variants. A region that is N from
  end to end (v1.1.1; live: SARS-CoV-2 records with 1,144 N over N1) is placed by the reference
  sequence on either side of the amplicon, taken once from the assay's `target.accession` and
  cached; without an accession it is still counted as not found.
- What is sent to NCBI: assembly listing requests and genome downloads (no oligo sequences).

### Exclusivity against a clinical organism list (v0.4.0)

A full `run` also resolves every organism name in a **clinical organism list** to an NCBI
taxonomy ID (Entrez Taxonomy, cached; never guessed — ambiguous or unresolved names are reported,
not silently dropped or picked at random) and searches it as its own **exclusivity** tier, exactly
like the near-neighbour and background tiers. The report gets a per-organism table (organism,
resolution, sites, best site, predicted amplicon) and a species/genus/family breakdown of every
off-target hit across all tiers.

```bash
qpcr-assay-check init my-assay --example
# edit my-assay/config.yaml: organisms.list_file, or leave it null for the packaged starter list
qpcr-assay-check run my-assay/assay.yaml -o results
```

**Per-assay exclusivity panels.** A single global list applied to every assay is often the wrong
panel — an STI assay and a respiratory assay do not have the same near neighbours. Give an assay
its own panel with `exclusivity_organisms` in its `assay.yaml`:

```yaml
exclusivity_organisms:
  - Mycoplasma genitalium
  - Trichomonas vaginalis
  - Ureaplasma urealyticum
```

`organisms.source` in `config.yaml` decides which list a run actually uses:
- `assay` (the default): the assay's own `exclusivity_organisms` when it defines one; an assay
  that leaves it empty falls back to the global list below, so existing assays keep working
  unchanged until they opt in.
- `global`: always the list from `organisms.list_file` (or the packaged starter list), even for an
  assay that defines its own `exclusivity_organisms` — for a lab that wants one shared panel across
  every assay regardless of what individual assay files contain.

The report states which one a run actually used (an "Exclusivity list source" line in
`results.xlsx`'s Summary sheet, `exclusivity.source` in `results.json`, and a notice at the top of
the Exclusivity section in `report.html`), so this is never silently ambiguous after the fact.

For a broader reference when curating your own organism list, see
[`docs/clinical_pathogen_panels.md`](docs/clinical_pathogen_panels.md): human pathogens typically
detected by real-time PCR, grouped by syndromic panel (respiratory, GI, meningitis/encephalitis,
bloodstream infection, STI, and more). It is general reference material, not itself wired into the
tool — see its own disclaimer.

The packaged list (`organisms.list_file: null`) is `src/qpcr_assay_check/data/clinical_organisms.yaml`:
a small, hand-picked, **non-authoritative starting point** (sexually transmitted pathogens, atypical
pneumonia bacteria, *M. tuberculosis* complex and other mycobacteria, common respiratory/other
viruses, human background) that every laboratory must review and edit for its own assay panel —
give `organisms.list_file` your own file with the same `categories:`/`organisms:` structure to
replace it entirely.

Resolving organism names uses the network (Entrez Taxonomy) but never sends the oligo sequences, so
it runs automatically before the confirmation prompt without needing `--yes`; declining still sends
no sequences (see `--dry-run`, which shows the organism-list name count but resolves nothing, since
resolution needs `NCBI_EMAIL`).

If the organism list also happens to include the assay's own intended target — a respiratory panel
that lists SARS-CoV-2 alongside the other pathogens a SARS-CoV-2 assay is checked against, for
example — that entry is automatically excluded from the exclusivity search: searching for it there
could only ever find the assay's own perfect, intended match, not evidence of cross-reactivity. The
organism-list row is still shown (never silently dropped), marked as the assay's own target rather
than given a `0` sites / `none` result that would otherwise look identical to a genuinely clean
finding.

### Inclusivity across the intended target (v0.4.0)

**Status with the exhaustive analysis (since 1.4.x):** the whole-fragment genome outcome (the
three best-copy sites together: detectable = all perfect or tolerated, primer-pair rule,
homopolymer setting and laboratory evidence included), pooled over the last
`inclusivity.verdict_window_years` (default 3) complete release years plus the current year.
Undetermined genomes are left out of the denominator and counted next to it; at risk counts as
not detected (the report also gives the figure including at risk). Below `warn_below_percent`
WARN, below `fail_below_percent` FAIL; fewer than `min_genomes_for_verdict` (100) genomes in the
window INCOMPLETE. When the pooled figure has no flags, a single year inside the window with at
least `min_genomes_per_year` (30) genomes below the FAIL limit gives Review (WARN; "release year
<year> on its own"); years outside the window never decide. The per-oligo and per-year tables are
diagnostics. With `inclusivity.status_axis: collection` (default `release`) the window counts
collection years instead (the table by collection year; "collection year <year> on its own"),
genomes without a usable collection date are left out of it and counted (more than
`max_undetermined_percent` of them: INCOMPLETE), and the release-year figure is given as
information. Next to the genome figure the report gives **distinct site
patterns**: the window's judged genomes with identical sites at all three oligos counted once
(information only; results.json `inclusivity.distinct`). The coverage section also gives detection per assembly level: for a multi-copy target, escapes that occur mainly in draft assemblies (Scaffold, Contig) and hardly in complete genomes point to repeat copies left unassembled rather than to the strain. Such a draft genome (Scaffold or Contig with more than one sequence, or a copy cut by a contig end) whose best copy fails and that carries fewer than half the median copies of the complete and chromosome-level genomes of the run (at least 5 of them, median 2 or more) counts as undetermined "copies possibly unassembled", not as an escape, unless one of those genomes fails with the same three genome sites; `variants.multicopy_unassembled: off` counts them as escapes. This can hide a real loss of copies, so they are listed (workbook sheet "Unassembled"). A region found by the chain locator counts as a copy when (a) at least `variants.min_anchored_bases` (32) of the fragment are in exact blocks, or (b) at least `variants.min_context_bases` (32) of the flanks around it are, on one side with the fragment touched or cut by a contig end, or on both sides, or (c) it matches the reference fragment over at least `variants.min_copy_identity` (0.75) with at least `variants.min_identity_anchored_bases` (16) anchored; weaker regions (e.g. an unrelated region found through one chance seed) are never judged. A genome whose copies of the region are all cut by a contig end (repeats such as rRNA operons break draft assemblies), or whose best whole copy fails, but that carries a detectable site of every role on the cut copies is "detectable from parts": by default its own class, left out of the percentages, because the sites may come from different copies (`variants.judge_from_parts: undetermined | detectable | off`). While not every genome listed by NCBI has been assessed yet (the per-run budget),
the status is Incomplete, and since 2026-10-07 that holds for an Exceeds limit too: the newest
genomes are assessed first, so a partial run is weighted to the most recent year and a figure can
cross a limit and cross back. The sentence then names what the limit would have made it ("Status:
Incomplete (Exceeds limit (below 80%) on the genomes assessed so far, held back while genomes are
still to assess ...)"), so the warning is visible without a filed Exceeds limit. The same holds
for each probe channel, since the status is the worst of the whole-assay figure and the channels.
Set `inclusivity.limits_need_complete_coverage: false` to file the Exceeds limit on the genomes
assessed so far; a Review and a no-flags figure wait either way, because missing evidence is
never "no flags".

Later runs of the same assay reuse the cache: genomes already stored are not downloaded again,
unless the locus definition or the scan method changed (then that locus is scanned again from
scratch). The report has no comparison with a previous run (removed in the overhaul,
2026-09-29); archive each run's folder to keep the yearly record.

You can also define an assay entirely on the command line:

```bash
qpcr-assay-check run --qc-only --name "My assay" \
  --forward GACCCCAAAATCAGCGAAAT --reverse TCTGGTTACTGCCAGTTGAATCTG \
  --probe ACCCCGCATTACGTTTGGTGGACC --probe-reporter FAM --probe-quencher BHQ1 \
  --template-type RNA --target-taxid 2697049
```

Command-line options override values in the assay file.

## Assay file

**Template:** [`examples/assay_template.yaml`](examples/assay_template.yaml) (also written by
`qpcr-assay-check init`) is a compact assay file: one line per oligo and a short `settings:`
with only what differs from the defaults (see the N. gonorrhoeae example for a filled one). Below
it, a commented reference lists every other option with its default; copy a line into
`settings:` (same indentation) only when an assay needs another value. Tests check that the
reference's defaults are the real ones and that no option is missing.

```yaml
assay_name: CDC 2019-nCoV N1
forward: GACCCCAAAATCAGCGAAAT      # 5'->3', DNA, IUPAC codes allowed
reverse: TCTGGTTACTGCCAGTTGAATCTG
probe: ACCCCGCATTACGTTTGGTGGACC    # sequence only; dye/quencher go below
probe_reporter: FAM
probe_quencher: BHQ1
probe_modifications: []            # e.g. [MGB]; any entry triggers a Tm-reliability warning
template_type: RNA                 # DNA | RNA
target:                            # a taxonomy ID and/or a reference accession
  taxid: 2697049
  accession: NC_045512.2
  gene: N
# reference_amplicon: ...          # optional; enables amplicon length/GC/overlap checks
```

Notes:
- Write oligos as DNA (T, not U), also for RNA targets. Dye and quencher names never belong in the
  sequence.
- Degenerate (IUPAC) oligos are expanded (cap: `oligo.max_degenerate_expansions`, default 64);
  every variant is evaluated and the worst one decides.
- `near_neighbour_taxids` and `exclusion_taxids` define the near-neighbour search tier of `search`.
- `off_target_exclude` lists taxa left out of every off-target search, each with a `reason`
  (and optionally a `name`). A tier taxon that contains one is searched with `NOT` it, and the
  report's "Searches" table shows what each tier was searched without, and lists every entry
  with its reason. It is meant for records NCBI files under the
  wrong taxon: for rotavirus A, the organism name "Porcine rotavirus" (10913) sits under
  rotavirus C but holds rotavirus A records. Never use it to hide a real cross-reaction.
  They must lie outside the target (checked by NCBI lineage before a search); a taxon inside the
  target belongs in `target.taxa` with its role.

### Several oligos per role, and oligo names (v1.3.0)

Some assays carry more than one forward primer, reverse primer or probe for the same target, when
lineages differ too much for a wobble base. Each role takes a plain sequence (as above; its name is
then the role), one named oligo, or a list of named oligos:

```yaml
forward: {name: NG-F, sequence: GTTGAAACACCGCCCGG}
reverse: {name: NG-R, sequence: CGGTTTGACCGGTTAAAAAAAGAT}
probe:
  - name: NG-P1
    sequence: CCCTTCAACATCAGTGAAA
    reporter: FAM          # optional per probe; else probe_reporter
    modifications: [MGB]   # optional per probe; else probe_modifications
  - name: NG-P2
    sequence: CTTTGAACCATCAGTGAAA
reference_amplicons:       # optional; one per lineage, or a single reference_amplicon
  - {name: lineage-1, sequence: ...}
  - {name: lineage-2, sequence: ...}
```

- Oligos of the same role are alternatives in the same reaction mix: for each record the
  best-binding one counts (fewest mismatches and gaps, then the cleanest 3' end). Probes with the
  same reporter are alternatives; probes with different reporters detect different regions.
- Names (letters, digits, `.`, `_`, `-`; unique; not ending in `_v` + a number, which labels
  degenerate variants) are used in the report, the workbook, `hits.tsv` and as BLAST query labels.
- QC checks every oligo, every dimer across the whole mix (including two alternatives), and the Tm
  spread of each role's alternatives. Each oligo is placed in the reference amplicon it fits best;
  an alternative that fits no reference is a warning when another oligo of its role fits.
- Specificity searches every oligo under its own name; predicted amplicons pair any forward with
  any reverse primer. Variant tables name the alternative seen in each row.
- Multi-copy targets: every stored copy of the region is assessed with every oligo, and each
  genome is judged by the copy the assay binds best (a PCR needs one copy it can amplify). The
  report's "Copies, coverage per oligo, and escapes" table shows copies per genome, how many
  genomes each oligo covers (and covers alone), genomes no oligo of a role covers, probe channels
  (`variants.probe_channels: any | all`) and the escapes: genomes without any detectable copy
  (graded mismatch class perfect or tolerated; see below).
- **Graded mismatch classes** ([docs/MISMATCH_CLASSES.md](docs/MISMATCH_CLASSES.md)): every oligo
  site on the target is *perfect*, *tolerated*, *at risk*, *likely failure* or *indeterminate*.
  Primers follow two published studies read in full: single mismatches in the last 5 nt by type
  and position after Stadhouders et al. 2010 (Table 1, Taq polymerase on DNA), farther positions
  and the number of mismatches per primer and per primer pair after Lefever et al. 2013. Gaps and
  homopolymer bulges, ambiguity codes in the genome and mismatches in MGB probes are
  *indeterminate* (no published basis). Inclusivity counts perfect + tolerated as detectable. The
  size of a mismatch effect differs between master mixes; a wet-lab check decides.
- Homopolymer bulges (a site that differs only by the length of a single-base run, no mismatch)
  are **not** counted as detectable by default (strict). `variants.homopolymer_bulges_detectable:
  true` counts them; the report shows the genomes with a detectable copy under both rules either
  way, since only a wet-lab check can show whether such a site amplifies.
- Genomes stored before v1.3.0 kept at most 5 copies; they are downloaded and scanned again once
  (within the per-run maximum), so every copy (up to 20) is assessed.
- Several reference fragments per locus are searched together; each copy is compared with the
  one that fits it best. Adding or changing a reference fragment changes the locus definition,
  so that locus is scanned again.
- A site that differs only by the length of a single-base run (e.g. a poly-T of 9 instead of 7)
  is aligned as a bulge with the 3' end intact and labelled "homopolymer length variant", rather
  than shown as 3'-end mismatches. Homopolymer lengths are also a known sequencing-error hotspot.
- Worked example (user-supplied sequences):
  [`docs/examples/neisseria_gonorrhoeae_two_probes.yaml`](docs/examples/neisseria_gonorrhoeae_two_probes.yaml).

### Laboratory evidence per oligo variant

Where the tool has no published basis (a single mismatch in an MGB probe outside its 3′-most 7
bases, a homopolymer length
difference in a primer site), a wet-lab test decides. Record the result in the assay file and
every genome with exactly that site variant takes it:

```yaml
evidence:
  - oligo: Entero-P
    variant: "........T........"   # copied from the report's "Variants per oligo" table
    outcome: detected               # detected | not_detected
    note: "RNA template, dilution series to the LoD, Ct +0.6; lab report QC-2026-014"
```

`detected` counts as tolerated, `not_detected` as likely failure (rule LAB); the in silico class
stays in the note. The report lists every entry with the number of records it was applied to,
and flags an entry that matched no site (usually a typo in the name or the variant).

### Taxa inside the target that are not the intended target

Some assays target a taxon but not all of it. An enterovirus assay for a human diagnostic lab must
not detect the rhinoviruses (which NCBI Taxonomy files inside the genus *Enterovirus*), and the
animal enteroviruses are simply not what it is for. List such taxa under `target.taxa`, each with
a role and a reason:

```yaml
target:
  taxid: 12059                                   # genus Enterovirus
  taxa:
    - {taxid: 3428501, role: must_not_detect, reason: "rhinovirus A"}
    - {taxid: 3428509, role: out_of_scope,    reason: "animal enterovirus (EV-G)"}
```

- Both roles are left out of the target search, inclusivity and the variant analysis (Entrez
  `NOT`), and **every oligo is still searched against them**.
- `must_not_detect`: searched as near neighbours; a predicted amplicon there counts against the
  specificity verdict, as for any off-target organism.
- `out_of_scope`: searched in their own tier and listed as what the assay *also detects*,
  information only, not part of the verdict (e.g. a pan-enterovirus assay amplifying pig
  enteroviruses is expected, not a specificity failure for a human lab).
- `exclude_taxids: [..]` still works as the short form of `must_not_detect` taxa.
- Every such taxon must lie inside the target (checked against NCBI Taxonomy when the run
  starts): an ancestor would empty the target search and search the target as off-target.
- Give such taxa by ID. The name "rhinovirus" resolves to the genus *Enterovirus* itself in
  NCBI Taxonomy (the former genus name is a synonym), so it cannot be used as an organism name.
- Records of such organisms that NCBI files under another taxon (e.g. "unclassified
  Enterovirus") stay in the target; the report says so.
- Supported with `variants.source: blast_partitioned`, not with `datasets`.
- Worked example (user-supplied sequences):
  [`docs/examples/enterovirus_realt.yaml`](docs/examples/enterovirus_realt.yaml).

### The example assay

`examples/cdc_2019-nCoV_N1.yaml` is the CDC 2019-nCoV N1 assay. Its file header documents the
verification: the oligos match two open-access papers that quote the CDC set, and a live check
showed that all three occur exactly in the SARS-CoV-2 reference genome NC_045512.2 (positions
28287-28358, a 72 bp product, which is also the shipped `reference_amplicon`). That shows the
sequences are real and consistent with the reference; it does not show they are what your
laboratory orders, so verify against your own supplier documentation.

## Configuration

`qpcr-assay-check init` writes `config.yaml` with every default and its meaning. Pass your own file
with `--config`; only the keys you set change, and unknown keys are rejected so a typo can never
silently fall back to a default. Reaction conditions (Na⁺, Mg²⁺, dNTP, primer and probe
concentration, annealing temperature), all QC thresholds and the structure limits live there.
`examples/config_annealing_55C.yaml` shows an override.

### Settings per assay (v1.3.0)

Everything specific to one assay belongs in the assay file itself, under `settings:`, with the same
structure as `config.yaml`; only what differs from the defaults needs writing:

```yaml
settings:
  reaction:
    annealing_temp_C: 60          # this assay's cycling protocol
  search:
    background_taxids: []         # skip the human background search
  variants:
    source: blast_partitioned     # a virus: Nucleotide records
    nucleotide_query: "25000:32000[SLEN]"
```

Order of precedence: built-in defaults, then a `--config` file (lab-wide), then the assay's
`settings:`. Allowed sections: `reaction`, `oligo`, `thresholds`, `search`, `specificity`,
`organisms`, `inclusivity`, `variants`. `ncbi` (servers, throttling, cache location) and `report`
stay lab-wide; the NCBI email and API key always come from environment variables. Unknown keys
are rejected, naming the assay file's settings. The report's Methods section lists the settings
that came from the assay file, and they count in the inputs hash (run budgets such as
`max_assemblies_per_run` excepted). So one file per assay:
`qpcr-assay-check run my_assay.yaml --yes`.

## Review status and exit codes

The tool re-checks an assay that is already in use; it does not pass or fail the assay. The report
is in three parts, printable on A4. **Part A**, the sign-off (about two pages): a sentence with how
many checks exceed a limit, need review or lack evidence; the required statements in one line; a
summary table, per thing checked its scope, the result in numbers, a status and a small figure
(Tm per oligo against the primer bands, the status window against the limits, coverage, each
off-target tier's closest primer site); target detection per year as stacked bars; per oligo
where the target genomes differ from it; the first "Needs attention" rows; the findings that need
a decision; and a box for the reviewer's decision (no action, monitor, wet-lab check, redesign;
filled in by the laboratory, never by the tool). **Part B** holds the evidence in the order of the
summary rows, **Part C** the rules text, methods, configuration and limitations. Every number in a
figure is also in a table or in the workbook (sheets "Inclusivity" and "Mismatch positions").

| Status | Code in results.json | Exit code | Meaning |
|---|---|---|---|
| No flags | PASS (`review_status` no_flags) | 0 | No limit crossed **and** every required analysis was run |
| Review | WARN (review) | 10 | A review (WARN) limit you configured was crossed |
| Exceeds limit | FAIL (exceeds_limit) | 20 | A FAIL limit you configured was crossed |
| Incomplete | INCOMPLETE (incomplete_evidence) | 30 | A required analysis was not evaluated |
| (invalid input) | | 64 | The assay or configuration file is invalid |

Precedence: exceeds limit > incomplete > review > no flags. Missing evidence never counts as "no
flags". `results.json` keeps the internal codes (`verdict`, PASS/WARN/FAIL/INCOMPLETE) so that
records written by earlier versions can still be compared, plus the readable `review_status`.
In the oligo QC tables a check is *within*, *outside the preferred range* (WARN) or *outside the
limit* (FAIL).

## NCBI access

NCBI asks every user to identify themselves. Set these environment variables (never commit them;
`.env.example` shows the names):

```bash
export NCBI_EMAIL="your.name@example.org"   # required for any network use
export NCBI_API_KEY="..."                   # optional; raises E-utilities from 3 to 10 requests/s
```

**Privacy note: `run` (unless given `--qc-only`) and `search` send the oligo sequences of the
assay to NCBI's public servers** for BLAST searches, and a full `run` also sends the resulting hit
accessions to NCBI's E-utilities to fetch sequence windows. This matters for proprietary assays.
Both commands always show the sequences and the planned searches first and ask for confirmation
(`--yes` skips the question; `--dry-run` sends nothing and needs no credentials). `run --qc-only`
and `validate` never use the network. A full `run` also sends the organism-list *names* (not the
oligo sequences) to Entrez Taxonomy to resolve them to taxonomy IDs; this runs automatically,
without its own confirmation, since it never sends anything proprietary (see
[Exclusivity](#exclusivity-against-a-clinical-organism-list-v040) above).

### Live smoke test (please run once)

The BLAST client was written without access to NCBI, so several behaviours are still unverified
(see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)). `scripts/smoke_test.py` checks them against the
real servers and writes `smoke_out/smoke_report.json` (without secrets, rewritten after every step):

```bash
pip install -e .
mkdir -p smoke_out
nohup python scripts/smoke_test.py > smoke_out/run.log 2>&1 &
tail -f smoke_out/run.log
```

| Option | Effect |
|---|---|
| `--quick` | Only the core searches (SARS-CoV-2 control and an influenza A restriction check) |
| `--max-wait-minutes N` | Give up on one search after N minutes (default 30); it stays resumable |
| `--human` | Also run the human-background search with the default settings (slow, see below) |
| `--probe-databases` | Try alternative databases for a faster human background search |

It sends only the published CDC N1 oligos. It also verifies those oligos against the SARS-CoV-2
reference genome record, which closes the verification gap noted in the example file.

**Timing to expect** (one measurement, 2026-09-21): a SARS-CoV-2-restricted search took about
one minute; a human-restricted search against `core_nt` took **61 minutes**. A `search` with the
default human background tier therefore takes roughly an hour or more. The default wait limit is
240 minutes and interrupted searches resume.

**Second live run (2026-09-22), v0.4.0 phase 4a additions:** entrez queries with 11, 40 and 100
taxids were all accepted (the true upper limit is still unknown, but 100 is a safe planning number);
taxonomy lineage parsing (species/genus/family) matched real output for all 5 sampled organisms; 38
of the 40 packaged organism-list names resolved through the real exclusivity-resolution path. One
important negative result: **combining `ENTREZ_QUERY` taxon restriction with a `[PDAT]` date filter
in a single BLAST call does not reliably restrict by date** (4 of 20 checked hit accessions fell
outside the requested window) — this rules out this project's originally planned inclusivity
design; see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the detail and the redesign it led to
(phase 4b, implemented: reuse the target tier's own search, bucket by date via ESummary afterwards).

**Third live run (2026-09-22), v0.4.0 phase 4b additions:** the renamed organism
`Mycoplasmoides pneumoniae` now resolves (39 of the 40 packaged organism-list names resolve; only
`Mycobacterium chelonae` remains unresolved). Inclusivity's own ESummary-based date lookup was
checked and works: `Eutils.esummary()`'s JSON shape matched a real response, the nuccore ESummary
docsum's date field is `createdate` (confirmed by extracting the correct year for two real
records), and NCBI does key the result by resolved UID rather than by the accession sent as input
(confirmed directly) — `fetch_years()` correctly recovers the right years despite this. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detail, including a smoke-test-script-only bug
this run uncovered and fixed (the shipped `inclusivity/dates.py` code was unaffected).

### Live validation of the specificity assessment (v0.3.0)

`scripts/validate_assessment.py` checks the pruning rules the specificity assessment relies on to
avoid fetching every hit (see [Specificity assessment](#specificity-assessment-v030) above) against
real NCBI hits, and reports how many `efetch` calls a real run makes:

```bash
export NCBI_EMAIL="your.name@example.org"
mkdir -p validation_out
nohup python scripts/validate_assessment.py > validation_out/run.log 2>&1 &
tail -f validation_out/run.log
```

Paste back `validation_out/validation_report.json` (no secrets). Exit code 0 means no rule was
contradicted in the sample; exit code 1 means at least one was, and the report lists the cases —
in that event the assessment's pruning must not be trusted until it is fixed. The default tier
(`--tier background`) reuses the same search as `run`, so it can take about an hour the first time
but is served from cache afterwards.

**First live run (2026-09-21, CDC N1 example, `--tier background`):** 905 relevant alignments, 244
ruled out without fetching, 661 needing a fetch (a real background-tier run for this assay makes
661 `efetch` calls — this replaces an earlier unmeasured "about 1,500" guess). Sample of 80 checked
(40 fetchable, 40 ruled out): **0 contradictions.** That covers one assay's background tier only —
re-run it (varying `--tier` and `--sample`) for other assays or tiers, and whenever the alignment or
pruning logic changes, rather than treating this one result as permanent proof.

## Limitations

- Thresholds are common-practice defaults, not acceptance criteria.
- Tm and dimer values are nearest-neighbour estimates. MGB/LNA/ZEN-type modifications are not
  modelled (a warning is raised).
- Structures are searched at the annealing temperature; one that forms only at lower temperatures
  may not be reported, and the same oligo can be flagged at one annealing temperature and not at
  another.
- The HTML report contains no JavaScript; its one chart (oligo Tm) is inline SVG, and the report
  makes no external requests. A test checks that no HTML tag loads another file or host; the only
  references are plain links from accessions and taxonomy IDs to their NCBI pages, opened on click.
- BLAST is a heuristic (exact 7-base seed): heavily mismatched binding sites can be missed, so "no
  hit" is not "no binding". Primer-BLAST and IDT OligoAnalyzer remain useful manual cross-checks.
- The remote client was validated against live NCBI once, for one assay; NCBI can change formats
  or behaviour, and a parse failure ends the run as an error rather than guessing.
- The re-alignment pruning rules (which hits can be skipped without fetching) follow from BLAST's
  documented scoring, and were checked live once (CDC N1, background tier, 0 contradictions in an
  80-hit sample; see [Live validation](#live-validation-of-the-specificity-assessment-v030) above) —
  one assay, one tier, a sample. Re-run `scripts/validate_assessment.py` for other assays or tiers
  before relying on a specificity verdict there.
- Amplicon pairing only expands the *primary* record of a BLAST hit group; core_nt merges identical
  sequences into one hit (observed: up to ~39 descriptions per hit), so a product on a merged
  record can be missed.
- Duplex Tm/ΔG for a mismatched site ignore a mismatch at the very 3' terminal base (treated as an
  unpaired overhang); priming risk is judged from the mismatch positions and clean-3'-nt count,
  never from Tm alone.
- Specificity covers only the tiers actually searched (near neighbours, background,
  exclusivity). The intended target is not searched as a tier unless `search.target_tier: true`
  (off since 2026-10-23): the variant analysis assesses every record of the target, which also
  shows whether each oligo matches it, and for a large target this search was the slowest of a run
  (influenza A, 1.68 million records: 19 hours). Its only output was a positive-control line.
- `ENTREZ_QUERY` taxon restriction is effective, not airtight: one "synthetic construct" record
  leaked into 3,715 live human-restricted hits (it carries a human source feature), and an
  influenza A record came back in an exclusivity search without influenza A (2026-10-21). Since
  2026-10-23 every hit is checked against the NCBI lineage of its own organism: a hit outside the
  taxa its tier searched is set aside, not assessed as an off-target site of that tier, and the
  findings list it. If the lineages cannot be read, every hit counts and the findings say so.
- The clinical organism list ships as a small, hand-picked, non-authoritative starting point (see
  `src/qpcr_assay_check/data/clinical_organisms.yaml`'s own header); every laboratory must review
  and edit it, or supply its own file, before relying on the exclusivity report.
- Organism-name resolution never guesses: an ambiguous or unresolved name is reported and left out
  of the exclusivity search rather than picked at random. Review `results.json`'s
  `exclusivity.unresolved` (or the report's Exclusivity section) after every run. Checked live
  (2026-09-22): 39 of the 40 packaged organism-list names resolve; the `[All Names]` synonym
  fallback did not catch "Mycoplasma pneumoniae"'s scientific-name rename (fixed by renaming the
  entry directly to *Mycoplasmoides pneumoniae*, which itself now resolves live) — a name that
  stops resolving is a real possibility worth checking for after any NCBI Taxonomy update, not just
  a corner case. `Mycobacterium chelonae` remains unresolved (cause unknown).
- **Inclusivity's originally planned design does not work**: combining `ENTREZ_QUERY` taxon
  restriction with a `[PDAT]` date filter in one BLAST call does not reliably restrict by date
  (checked live, 2026-09-22: 4 of 20 checked hit accessions fell outside the requested window).
  Inclusivity is built from every genome of the target instead (the exhaustive variant
  analysis), bucketed by release year.
- **Docker's default user is non-root (uid 1000)**: a bind-mounted host directory not owned by
  that uid needs `--user "$(id -u):$(id -g)"` on `docker run` (or a `chown` to uid 1000
  beforehand), or `init`/`run` will fail with a permission error writing into it. Confirmed live
  (2026-09-22): the image builds, and `init`, `run --qc-only`, and a full network run against real
  NCBI all completed correctly through the container.
- **If the organism list also includes the assay's own target** (a respiratory panel listing
  SARS-CoV-2 alongside a SARS-CoV-2 assay's other targets, say), that entry is automatically
  excluded from the exclusivity search rather than reported as an off-target hit against itself —
  found and fixed from the user's first full live run, then confirmed fixed on a second live run
  (predicted off-target amplicons dropped from 500 to 0). See "Exclusivity" above and
  `docs/ARCHITECTURE.md`.
