# qpcr-assay-check

Re-evaluate a real-time PCR (TaqMan) assay each year against all current public NCBI sequence
data: which genomes of your target still match your primers and probe, which escape, and whether
anything you must not detect is now predicted to amplify.

- **Every genome, not a sample.** Every genome assembly (bacteria, NCBI Datasets) or every
  Nucleotide record (viruses) of the target is checked, in resumable batches. Multi-copy targets
  are judged by the best-binding copy.
- **A graded mismatch class for every primer and probe site**: perfect, tolerated, at risk,
  likely failure or indeterminate, from published primer-mismatch studies (Stadhouders 2010,
  Lefever 2013), with the rule and source shown for each class.
- **"Needs attention"**: the forward, probe and reverse combinations that put detection at risk,
  with the organism types, release years and example accessions.
- **Specificity per search tier**: the taxa you must not detect, a clinical organism list and the
  human background, by remote taxon-restricted BLAST with full-length re-alignment and predicted
  off-target amplicons.
- **A record for your quality system**: an HTML report, JSON record and Excel workbook with the
  tool version and a SHA-256 hash of the inputs.
  NCBI is only used remotely; there is no local database to maintain.

> **In silico analysis does not replace experimental validation.** The laboratory must verify
> this software within its own quality system before relying on its output.

## Example: an enterovirus assay

The whole-fragment table shows which site variants occur *together* on one genome and what that
means for detection. Its first part, "Needs attention", lists the combinations that are not
detectable, most frequent first per outcome:

[![The "Needs attention" table in the HTML report](docs/images/needs_attention_enterovirus.png)](docs/images/needs_attention_enterovirus.png)

Each site is written against its oligo in the column header: a dot is a matching base, a letter a
mismatch in the genome, a grey letter a base that matches only through a degenerate code (the
oligo's own, or an ambiguity code in the genome), the primer 3′ end is underlined; (1) and (2) say
which of the two forward primers binds best. Next to a site's class: how often that site variant occurs among all records.
A genome's outcome is its worst site, or likely failure when the two primers together carry too
many mismatches (Lefever 2013). "Undetermined" (further down the table) is a single mismatch in
an MGB probe: no published data say whether it matters, so those genomes are counted neither as
detected nor as escapes.

What a laboratory would do with these rows: the 265 poliovirus type 2 records share one at-risk
F2 variant, so a template of that variant is worth testing, and worth checking whether it comes
from one study; the small likely-failure groups (4 to 12 records) are worth a look at their
sequence quality and origin first.

*Example from a run on 2026-09-25 against that day's NCBI data (qpcr-assay-check 1.4.0
during development). Numbers change as NCBI grows; they illustrate the output and are not
a performance claim for this assay. Classes present published primer-mismatch data, not predicted
Cq values. The oligos are an in-house enterovirus assay supplied by the user, not checked against
a publication ([docs/examples/enterovirus_realt.yaml](docs/examples/enterovirus_realt.yaml)).*

## Who it is for, and what it is not

For clinical microbiology laboratories that re-evaluate their own TaqMan assays once a year, and
for the reviewers of that evaluation. It is not a primer design tool, not a validation, and it
does not predict Ct values or analytical sensitivity: it shows where public sequences differ from
your oligos and how published data classify those differences.

## Install

Docker, no Python needed (the image holds only the tool; nothing is downloaded at build time
beyond its Python packages):

```bash
git clone https://github.com/zmeel/qpcr-assay-check.git
cd qpcr-assay-check
docker build -t qpcr-assay-check .
```

Or with Python 3.11 or newer:

```bash
pipx install git+https://github.com/zmeel/qpcr-assay-check.git
```

The image installs the exact package versions of `requirements.lock`, checked by their SHA-256
hashes. Docker details (users, bind mounts, running in the background, refreshing the lockfile):
[docs/USER_GUIDE.md](docs/USER_GUIDE.md#install).

## Quick start

```bash
# a starter assay file with every option explained
qpcr-assay-check init my-assay

# edit my-assay/assay.yaml, then check it without running anything
qpcr-assay-check validate my-assay/assay.yaml

# a full run: shows the oligos and planned searches, asks, then sends them to NCBI
export NCBI_EMAIL="your.name@example.org"   # required by NCBI
export NCBI_API_KEY="..."                   # optional, allows more requests per second
qpcr-assay-check run my-assay/assay.yaml -o results
```

With Docker, prefix the commands with
`docker run --rm --user "$(id -u):$(id -g)" -e NCBI_EMAIL -v "$PWD/work:/work" qpcr-assay-check`
and add `-y` to `run` (there is no terminal to answer the question).

A first run takes from tens of minutes to several hours, depending on the size of the target and
the load on NCBI: the searches are queued remotely, and the variant analysis works through the
genomes in batches of a configurable size (run again to continue). Results are cached, so a rerun
the same week only redoes the analysis. `run --dry-run` shows what would be sent without sending
anything; `run --qc-only` uses no network at all.

**The oligo sequences are sent to NCBI's public servers.** This matters for proprietary assays.

## Browser interface

The same tool, in a browser, for one person on a LAN or VPN: edit assay files with live checks,
see the search plan and confirm it, follow runs, read reports and download records. It runs in
the same Docker image behind a password:

```bash
echo "QAC_UID=$(id -u)" >> .env; echo "QAC_GID=$(id -g)" >> .env
sh scripts/build_gui.sh     # docker compose build, with the commit each record names
docker compose run --rm gui gui set-password --work /work
docker compose up -d        # http://<host>:8080 (QAC_PORT in .env for another port)
```

Details: [docs/USER_GUIDE.md](docs/USER_GUIDE.md#browser-interface-v210) and the wiki page
*Browser interface*. Do not forward its port from the internet.

## What the report contains

- **Summary of this year's check**: a table with each thing checked, its result in numbers and a
  status (no flags, review, exceeds limit, incomplete),
  then a box for the reviewer's decision. The tool does not pass or fail the assay; missing
  evidence is never shown as "no flags".
- **Variant summary**: coverage per oligo and the escapes (genomes without a detectable copy),
  the whole-fragment table (above), then the variants per oligo, each with how often it occurs.
- **Mismatch classes**: per site, with the rule and source; see
  [docs/MISMATCH_CLASSES.md](docs/MISMATCH_CLASSES.md).
- **Inclusivity**: the status uses the whole fragment over the last 3 years plus the current one;
  per year the whole fragment and each oligo, against the number of records NCBI
  lists for that year.
- **Specificity**: per search tier whether any off-target amplicon is predicted, which primer
  carries the discrimination and its closest site, and whether anything was left unassessed; the
  products and closest sites per species follow.
- **Oligo quality control** (Tm, GC, hairpins and dimers), folded near the end: it depends only
  on the oligo sequences.

Every row the report condenses is in the Excel workbook. An assay with several channels (e.g. a
genus and a species probe) gets detection per channel, each over its own target taxon.

## The assay file

The enterovirus assay of the example (shortened; the full file is
[docs/examples/enterovirus_realt.yaml](docs/examples/enterovirus_realt.yaml)):

```yaml
assay_name: Enterovirus (realT, in-house)
forward:                                   # two forward primers in the same mix
  - {name: realT-Entero-F1, sequence: TCTGCAGCGGAACCGACTA}
  - {name: realT-Entero-F2, sequence: TCTGTGGCGGAACCGACTA}
reverse: {name: realT-Entero-DHU-R, sequence: RATTGTCACCATAAGCAGCCA}   # R = A or G
probe:
  - {name: Entero-P, sequence: AAACMCGGACACCCAAA, reporter: FAM, modifications: [MGB]}
template_type: RNA
target:
  taxid: 12059                             # genus Enterovirus
  taxa:                                    # inside the genus, but not the intended target
    - {taxid: 3428501, role: must_not_detect, reason: "rhinovirus: Enterovirus alpharhino"}
    - {taxid: 3428503, role: must_not_detect, reason: "rhinovirus: Enterovirus betarhino"}
    - {taxid: 3428504, role: must_not_detect, reason: "rhinovirus: Enterovirus cerhino"}
    - {taxid: 3428509, role: out_of_scope, reason: "animal enterovirus: Enterovirus geswini (EV-G)"}
    # ... more rhinovirus and animal enterovirus taxa in the full file
reference_amplicons:
  - {name: EV-fragment, sequence: TCTGCAGCGGAACCGACTACTTTGGGTGTCCGTGTTTCCTTTTATTCTCATGTTGGCTGCTTATGGTGACAATT}
exclusivity_organisms: [Parechovirus]
settings:
  variants:
    source: blast_partitioned              # viruses: every Nucleotide record
    nucleotide_query: "6500:8500[SLEN]"    # near-complete genomes only
```

`must_not_detect` taxa are part of the specificity status; `out_of_scope` taxa are searched and
listed for information only. Several oligos per role (alternatives in the same mix), degenerate bases, reference amplicons,
taxa inside the target that the assay must not detect, and every setting: see
[the commented template](examples/assay_template.yaml) and the
[user guide](docs/USER_GUIDE.md#assay-file).

## Using it in a quality system

- Each run writes a folder with `report.html` (self-contained, no scripts, no external requests),
  `results.json`, `results.xlsx` and `hits.tsv`. Archive the folder; the report states the tool
  version, the settings and the SHA-256 hash of the inputs.
- Later runs of the same assay reuse the cache: only genomes not stored before are downloaded.
- Record your own wet-lab results per oligo variant in the assay file (`evidence:`): genomes
  with that exact variant then take the laboratory's outcome instead of the in silico class
  ([user guide](docs/USER_GUIDE.md#laboratory-evidence-per-oligo-variant)).
- Exit codes follow the review status (0 no flags, 10 review, 20 limit exceeded, 30 incomplete,
  64 invalid input), so a
  run can be scripted.
- All thresholds are defaults drawn from common practice or the cited studies: review them for
  your laboratory ([docs/USER_GUIDE.md](docs/USER_GUIDE.md#configuration)).

## NCBI use

Remote only: BLAST (URL API), E-utilities and NCBI Datasets. The tool identifies itself with your
e-mail address (from `NCBI_EMAIL`, never from a file), keeps to NCBI's request limits, polls
politely and caches every result. See [docs/USER_GUIDE.md](docs/USER_GUIDE.md#ncbi-access).

## Limitations that change the interpretation

- Public databases are biased: some types, countries and outbreaks are sequenced far more than
  others, and a year's records are those published that year, not those collected.
- Sequencing errors and consensus ambiguity codes appear as variants; homopolymer runs are
  especially error-prone.
- The mismatch classes come from primer studies on DNA with one polymerase. The probe rules rest
  on far less: a single mismatch under the MGB (the probe's 3'-most 7 nt) is graded likely failure
  after Kutyavin 2000, one further toward the 5' end has no published outcome (shown as
  undetermined), and the deletion thresholds come from one study of 25-28 nt linear probes, so a
  shorter or MGB probe is graded but flagged as outside the measured range
  ([rules](docs/knowledge/rules/index.md) names the evidence per rule).
- BLAST is a heuristic: "no hit" is not proof of "no binding". Products from a single primer
  binding both strands are not predicted.
- Specificity covers only the tiers that were searched.
- None of this is a validation of the assay.

The complete list: [docs/USER_GUIDE.md](docs/USER_GUIDE.md#limitations).

## The knowledge base

Why the tool judges a site the way it does is kept in the repository, not only in the code:
[docs/knowledge/](docs/knowledge/index.md) is a knowledge bundle in the
[Open Knowledge Format](https://github.com/GoogleCloudPlatform/open-knowledge-format) v0.2 —
over 170 markdown files, one concept each, with YAML frontmatter and relative links, readable on
GitHub or in any markdown viewer.

| Folder | What is in it |
|---|---|
| [rules](docs/knowledge/rules/index.md) | Each grading rule: what it says, what it rests on, and where the evidence stops |
| [sources](docs/knowledge/sources/index.md) | The papers, reviews and NCBI documentation the rules rest on |
| [decisions](docs/knowledge/decisions/index.md) | Dated decisions, with what each one changed |
| [assays](docs/knowledge/assays/index.md) | The example assays: where the sequences come from, what was checked |
| [runs](docs/knowledge/runs/index.md) | Live runs and their key numbers |
| [ncbi](docs/knowledge/ncbi/index.md) | NCBI behaviour checked against current documentation or measured live |
| [components](docs/knowledge/components/index.md) | What each part of the code does, linked to the source |
| [open](docs/knowledge/open/index.md) | Open items: review points not taken up, checks still to do |
| [sessions](docs/knowledge/sessions/index.md) | What each working session did, newest first |
| [settings](docs/knowledge/settings/index.md), [releases](docs/knowledge/releases/index.md) | The default configuration and the release history (generated) |

Two things it is for. **Traceability**: a reviewer can follow any class in a report to the rule,
the rule to its source, and the source to what was and was not measured — a rule calibrated on
25–28 nt linear probes says so, and a site outside that range is flagged in the report rather
than quietly graded. **Honest provenance**: every concept carries its trust tier in its
frontmatter. A concept starts `draft` and unverified; it becomes `stable` only once the
laboratory has read it and agrees, recorded as `verified: { by: human:<id>, at: <timestamp> }`.
Nothing is marked verified on the reader's behalf. Concepts about live data carry `stale_after`,
after which they must be checked again.

Start at [docs/knowledge/index.md](docs/knowledge/index.md), or read
[about.md](docs/knowledge/about.md) for how the bundle is organised and how far to trust it.
[status.md](docs/knowledge/status.md) is where the project stands today.

For browsing rather than reading file by file:

```bash
python scripts/knowledge_viewer.py    # writes work/knowledge-viewer.html
```

One self-contained HTML file, no external requests: a map of every concept and its links, a list
with each concept's review state, search, and a reading panel showing a concept's sources, its
links and what cites it.

## Documentation

| Document | Content |
|---|---|
| [docs/USER_GUIDE.md](docs/USER_GUIDE.md) | Install, commands, assay file, configuration, NCBI access, all limitations |
| [docs/MISMATCH_CLASSES.md](docs/MISMATCH_CLASSES.md) | The mismatch classes, their rules and sources |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Design, and the NCBI behaviour it relies on (verified live) |
| [CHANGELOG.md](CHANGELOG.md) | Release history |
| [docs/FEATURE_IDEAS.md](docs/FEATURE_IDEAS.md) | Proposed features, not started |
| [docs/knowledge/](docs/knowledge/index.md) | The knowledge base: rules, sources, decisions, runs, open items (see above) |

## Development

```bash
pip install -e ".[dev,gui]"
ruff check . && pytest -m "not live"   # live NCBI tests are never run in CI
```

## License

Apache License 2.0, see [LICENSE](LICENSE). The software is provided without warranty.
