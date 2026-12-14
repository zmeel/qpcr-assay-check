---
type: Run
title: Campylobacter spp. (duplex, VIC), 2026-12-09 (01:07Z, after several runs)
description: "First live runs of the Campylobacter spp. PCR (commit a5b77df): Exceeds limit, Helicobacter and Arcobacter amplicons detected by the probe; 99.2% of 44,452 genomes collected 2023-2026 detectable, but C. fetus, C. concisus, C. hyointestinalis, C. ureolyticus and others fail at the MGB probe; coverage 100,000 of 166,584 assemblies, still Incomplete."
tags: [run, campylobacter]
status: draft
stale_after: 2027-03-09T00:00:00Z
generated: { by: claude-code/agent, at: 2026-12-09T10:00:00Z }
sources:
  - id: report
    resource: the user's report of run 2026-12-09T01:07:48Z (campylobacter-spp.-duplex-vic-channel-…-abede4ab, uploaded in the session of 2026-12-09, not in the repository)
    title: Report of the 01:07Z run
  - id: assay
    resource: ../assays/campylobacter-duplex.md
    title: Campylobacter duplex
---

# Run

Inputs hash `abede4ab...`, v2.3.0 plus the duplex files (commit `a5b77df`). The oligo design
was carried over from 2026-12-07.[^report]

**Where the amplicon lies.** The off-target amplicons sit at about positions 1,165-1,260 of 16S
rRNA records (e.g. NR_181839.1): the target is the 16S rRNA gene. The supplied reference does
not say so.

**Exceeds limit**, from the near neighbours (Helicobacter, Arcobacter): 77 amplicons, 59
detected by the probe. Most are 16S rRNA sequence records, not genomes.
- **Detected by the probe:**
  - *H. winghamensis*: 17 of 32;
  - *H. turcicus*: 12;
  - uncultured *Arcobacter* sp.: 22;
  - *Candidatus* Arcobacter sulfidicus: 1;
  - *Helicobacter* sp. J2103: 1.
- **Amplified but not detected:** most *Arcobacter* species, at 4-7 primer mismatches.

**Incomplete:**
- **Clinical organism list and human background:** Camspp-R cut at 2,000 sites
  (`max_sites_per_query`). No amplicon in either tier.
- **Coverage and inclusivity:** 100,000 of 166,584 assemblies assessed; 66,535 to go, about four
  more runs at 20,000.

**Inclusivity so far:** 99.2% of 44,452 genomes collected 2023-2026 detectable, 348 likely
failure (0.78%). Over all 98,964 genomes with the region, the detectable ones are *C. jejuni*,
*C. coli*, *C. upsaliensis* and others. The failures are at the 13-mer MGB probe:
- **Missed as whole species** (two probe mismatches, one of them at the probe's 3′ end under
  the MGB: likely failure under R9):
  - *C. fetus* (all three subspecies listed), 386 genomes;
  - *C. concisus*, 194;
  - *C. hyointestinalis* and others, 77;
  - *C. ureolyticus*, 25;
  - *C. hepaticus*/*C. bilis*, 22;
  - *C. insulaenigrae*, 16.
- **Single probe mismatches under the MGB** (−2 G-T, −4 G-T):
  - 345 *C. jejuni* genomes and a few *C. coli* and *C. lari*, mostly contigs;
  - about 0.35% of the *C. jejuni* genomes.

**Region not found:** in 839 assemblies.

**Length:** 19 A4 pages; the decision box is on page 3.

# Coverage complete, 2026-12-14 10:42Z

Commit `a9adfa3`, inputs hash `1d9b6b9a...`.

**Coverage:** 166,661 of 166,713 assemblies assessed (3 to go). The region was found in 165,355.
The clinical organism list is now complete, with no amplicon.

**Results unchanged:**
- *Helicobacter* and *Arcobacter* amplicons: Exceeds limit.
- 99.2% of 44,596 genomes collected 2023-2026 detectable.

**Probe Camspp-P:** 163,217 perfect, 2,125 likely failure.
- **The −8 C-A plus −1 G-T variant:**
  - *C. fetus*: 558 genomes, plus 37 subsp. *testudinum*;
  - *C. concisus* group: 440;
  - *C. hyointestinalis*, *C. vicugnae*, *C. coli* and others: 163;
  - *C. ureolyticus*: 35;
  - *C. sputorum*: 21.
- **Single mismatches under the MGB in *C. jejuni*:**
  - −2 G-T: 397;
  - −4 G-T: 148;
  - −5 C-A: 23.

**Compared with a colleague's BLAST analysis (2026-11-19, Word document):** 4,846 BLAST
sequences, 66 unique, mismatches counted per oligo position. Both analyses find the same
variants at the same positions:

| Oligo | Colleague (target-strand position) | This tool (position from the 3′ end) |
|---|---|---|
| Probe | positions 1 and 8, about 24% of sequences | −1 and −8 |
| Forward | position 18 (16%) | −6 |
| Forward | position 14 (2.8%) | −10 |
| Reverse | positions 18 and 19 | −18 and −19 |

The shares differ: about 24% of the BLAST sequences against 1.3% of the genomes. A BLAST set
weights species diversity (many 16S records of *C. fetus*, *C. concisus* and others); the
genome set is mostly *C. jejuni* and *C. coli*. Neither is the population.

**The colleague's probe suggestions,** checked against the reference:
- **Suggestion 1, TGCTCCACCTCGCG:** shifted 2 nt to the probe's 5′ end. It still has 1 mismatch
  for *C. fetus*, at −7, under the MGB. Its site abuts the reverse primer site (0 nt).
- **Suggestion 2, TGCTCCAYCTCGCG:** matches *C. fetus*.
- **In both:** the *C. jejuni* −2 variant moves to the probe's 3′ terminal base.

# Related

- [Campylobacter duplex](../assays/campylobacter-duplex.md)

[^report]: Report of the 01:07Z run
[^assay]: Campylobacter duplex
