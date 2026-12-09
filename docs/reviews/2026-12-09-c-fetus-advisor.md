# Advice: detecting C. fetus with the Campylobacter spp. PCR (2026-12-09)

Requested by the user on 2026-12-09 on the Campylobacter spp. record of 2026-12-09 01:07Z ("Ask
the advisor about detecting C. fetus. It should be detected") and given by a subagent of the
Claude Code session. It wrote no repository file. It did fetch RefSeq 16S records from NCBI for
its cross-check (a reference-strain sample, not the population; its table is kept in the
session's scratchpad, not here).

The candidate probe sequence in it is the record's own C. fetus site variant applied to
Camspp-P, labelled by the advisor as not verified; it is no laboratory oligo and goes into an
assay file only with the user's approval.

This file holds that advisor's report as delivered, unedited. It is an opinion, not a project
decision: what was taken up is recorded in `README.md` in this folder, in CHANGELOG.md and in
the knowledge bundle's session pages.

---

# Campylobacter spp. (VIC) channel and C. fetus: advice

Advisor, 2026-12-09. Advice only; nothing in the repository was changed.
In silico analysis does not replace experimental validation, and the laboratory must verify the
software within its own quality system before relying on it.

Labels used below:
- **[evidence]**: read from the report, the repository docs, or NCBI records I fetched today.
- **[judgement]**: my expert opinion. No source was checked in this session.

---

## Bottom line

- **The sequence finding is solid; the size of its effect is not.**
  - C. fetus really does differ from Camspp-P at two positions. I confirmed this in 5 independent
    RefSeq C. fetus 16S records (appendix).
  - Whether this means "no VIC signal" or only "a weaker, later VIC signal" is expert judgement.
    Only a wet-lab test can settle it.
- **The probe cannot be lengthened where it is.** It sits 1 nt from the forward primer and 2 nt
  from the reverse primer.
- **The practical routes are:**
  - a second VIC MGB probe matching the C. fetus site; or
  - a separate C. fetus PCR.
- **A second probe also picks up other species.** The C. fetus probe site is shared by
  C. concisus, C. curvus, C. showae, C. hyointestinalis and several other species. It is also
  shared by *Helicobacter cinaedi* and *H. fennelliae*. So a second probe would make the channel
  detect that whole group, not C. fetus alone.
- **Do this first, before any redesign:** test the current duplex on C. fetus reference strains.
  This is cheap and decisive.

---

## 1. How plausible and how strong is the prediction?

### What is evidence

- **[evidence] The sequence difference.**
  - The report gives the probe-site variant `.....T......A` against Camspp-P
    (5′-CTCCACCTCGCGG-3′). In the report's notation this is −8 C-A and −1 G-T.
  - The same variant occurs in all 386 C. fetus genomes assessed so far: 302 C. fetus,
    66 subsp. venerealis, 9 subsp. fetus, and a few others.
  - 11 of these are complete genomes. The tool judges each genome by its best copy, so in those
    11 complete genomes **no** 16S copy has a detectable site. All rRNA copies carry the variant.
  - So this is not a draft-assembly artefact that hides a good copy.
- **[evidence] My independent cross-check, done today.** I fetched the RefSeq 16S
  targeted-loci records (NCBI BioProject 33175). All five C. fetus records have the identical
  site, sense strand TCGCGAGATGGAG:
  - NR_118514.1 and NR_043597.1: strain ATCC 27374;
  - NR_118515.1 and NR_043598.1: subsp. venerealis NCTC 10354 / ATCC 19438;
  - NR_133993.1: subsp. testudinum 03-427.

  In all five, the forward primer has the same −6 mismatch, and the reverse primer is perfect
  (one record shows 1 mismatch at −18). These are type and reference strains, a sample, not the
  population.
- **[evidence] What R9 rests on** (docs/MISMATCH_CLASSES.md, section 6):
  - **A single mismatch in the 3′-most 7 nt of an MGB probe → likely failure.** This is based on
    Kutyavin et al. 2000 (NAR 28:655), who measured duplex Tm and one real-time PCR experiment
    (a 12-mer with a mismatch 5 nt from the 3′ end gave no meaningful signal).
  - **Kutyavin also reported weaker discrimination in some cases.** A/C at the terminal base
    and C/A at position 6 discriminated less, and the authors could not explain why.
  - **"Two or more mismatches in an MGB probe → likely failure" is expert judgement.** The doc
    says so itself. No study measured this pair of mismatches in this probe.
- **[evidence] The forward primer** has −6 C-A on C. fetus. That is tolerated under R2, but the
  report shows ΔTm −7.0 °C and "Tm ≤ annealing".

### What is judgement

- **[judgement] Direction: probably right.**
  - In a 13-mer, −8 C-A is an internal mismatch that replaces a G:C pair. It lies at the edge of
    the MGB footprint, which can slide 1–2 bp.
  - On its own, I would expect this mismatch to cost several degrees, in the range Kutyavin
    reports for single mismatches.
  - Together with the terminal mismatch, I expect clearly reduced probe binding at 60 °C.
- **[judgement] Magnitude: uncertain.**
  - The −1 mismatch is a **G·T wobble at the terminal base**. That is the mildest mismatch type
    at the position where mismatches usually cost least.
  - R9 counts it as fully as an internal one because it lies under the MGB. That rule may
    overstate its effect.
  - So a realistic outcome range runs from "no VIC signal" to "VIC signal several cycles late
    with a lower plateau". In the second case, high-load samples or isolates would still be
    detected, and low-load samples might not.

### What could make the prediction wrong

**Too pessimistic (C. fetus is in fact detected):**
- The terminal G·T may cost little.
- 16S is multi-copy: about 3 copies per genome; the report gives a median of 3 in complete
  genomes. Multiple copies raise template amount but do not remove the mismatch.
- High template loads, such as isolates or blood-culture material, may still cross the
  threshold.
- Threshold and baseline settings decide whether a low plateau is called.

**Too optimistic (detection even worse than predicted):**
- The forward-primer mismatch (ΔTm −7 °C) adds to the probe loss, so amplification itself may
  be less efficient.
- In stool, C. fetus loads may be low.

**Neither direction (the sequence finding itself):**
- Draft-assembly consensus is not a concern here: the complete genomes agree with the drafts,
  and so do the RefSeq records.
- Coverage is incomplete: 100,000 of 166,584 assemblies assessed, newest first. The C. fetus
  count will change, but I do not expect the conclusion to change. **[judgement]**

---

## 2. Options, ranked by value against effort and risk

The geometry from the assay file **[evidence]**:
- the forward primer ends 1 nt before the probe's 3′ (MGB) end;
- the reverse primer starts 2 nt after the probe's 5′ end;
- the probe and the reverse primer bind the same strand.

So the probe cannot be lengthened at the 5′ end, because it would overlap the reverse primer. It
cannot sensibly be lengthened at the 3′ end either: it would become complementary to the forward
primer, and the C. fetus mismatch would stay under the MGB. "Moving or lengthening the probe"
therefore means redesigning the primers as well.

| Rank | Option | Fixes | Does NOT fix | Effort | Main risks |
|---|---|---|---|---|---|
| 0 (do first) | **Wet-lab test of the current assay** with C. fetus strains | Settles the question. If C. fetus is detected adequately, nothing else is needed. | – | Low: a few runs | None. Needs quantified DNA and a C. jejuni comparator. |
| 1 | **Second VIC MGB probe** at the same site, matching the C. fetus variant; same primers | C. fetus (all 3 subspecies) and the whole group sharing the site: C. concisus, C. curvus, C. showae, C. rectus, C. hyointestinalis, C. sputorum, C. mucosalis, C. lanienae (some), C. iguaniorum, C. pinnipediorum, C. canadensis | C. ureolyticus, C. hominis, C. gracilis, C. peloridis, C. corcagiensis (an extra −5 C-A under the MGB remains); C. hepaticus/bilis; C. insulaenigrae; C. avium; the C. jejuni minority variants at −2/−4 | Moderate: 1 oligo; probe-ratio titration; re-validation of the VIC channel; check that the FAM channel is unaffected | **H. cinaedi and H. fennelliae have exactly the C. fetus probe site** (RefSeq check). They are held back only by primer mismatches: 5 forward and 4 reverse for H. cinaedi, including −6 in both. That is likely failure in silico under R8, but at high load **[judgement]** mismatched primers can still amplify. Other risks: a lower Tm (see section 3); a self-complementary 3′ end; slightly higher VIC background from two probes; some competition with Camspp-P on C. jejuni. |
| 2 | **Separate C. fetus PCR**, either as a third channel or as a separate or reflex PCR | C. fetus only, reported by name | Everything else in the list | High: choose and verify a published or new C. fetus-specific target; optimise a triplex or add a separate test; full validation | Triplex optimisation and dye calibration. A separate test adds workflow. It does not change the VIC channel's specificity. |
| 3 | **Degenerate probe** (Y at −8, R at −1) | Same as option 1 | Same as option 1 | Like option 1 | Worse than option 1: four sequences in one oligo, so only about a quarter of it matches C. jejuni (a likely LoD loss for the main target), with no control over the ratio. Ask the vendor whether a mixed base next to the MGB-NFQ is offered at all. **Dominated by option 1.** |
| 4 | **Move the probe, or redesign the genus assay** (other 16S region or another gene) | Depends on the design | – | Very high: new assay and full validation | Worth it only if the Helicobacter/Arcobacter cross-reactivity, which already exceeds a limit, is also to be fixed. 16S genus assays are inherently close to these genera. **[judgement]** |
| 5 | **Lower the annealing temperature** to tolerate mismatches | Unpredictable | – | Low | Affects both channels and loosens specificity, which is already a problem. **Not recommended.** |
| – | **Accept and document the gap** | – | C. fetus and the whole group | Low: an intended-use statement and a limitation on the report | Contradicts the user's requirement. Acceptable only if the user changes the requirement, or as an interim measure while option 1 or 2 is prepared. |

### Clinical relevance of the collateral species [judgement, not checked against literature here]

- **C. fetus.**
  - Rare in stool, but clinically important: invasive infections such as bacteraemia and
    endovascular infection in elderly, immunocompromised and pregnant patients.
  - Often missed by standard 42 °C cephalosporin-containing stool culture.
  - Usually diagnosed from blood culture by MALDI-TOF, not by stool PCR.
  - Detecting it in stool is a real but small gain.
- **C. concisus, curvus, showae, rectus.**
  - Mainly oral flora. C. concisus is often found in stool of healthy people, and its role in
    gastroenteritis is debated.
  - Detecting them would raise "Campylobacter spp. positive, C. jejuni negative" results that
    routine culture will not confirm (C. concisus needs hydrogen-enriched atmosphere).
  - This is the main clinical cost of option 1. Clinicians need a report comment for it.
- **C. hyointestinalis.** A rare zoonotic cause of enteritis. Detecting it is acceptable.
- **C. ureolyticus.** Significance uncertain; neither option fixes it.

**What the user must decide:**
- **If the lab wants "C. fetus" as such:** option 2.
- **If "Campylobacter spp." may include the oral/emerging group:** option 1 is the better
  value.

### What the tool can and cannot check

**The tool can:**
- run a copy of the assay file with both probes in the VIC channel. This is the same set-up as
  docs/examples/neisseria_gonorrhoeae_two_probes.yaml. It shows the coverage gain per species and
  which Helicobacter/Arcobacter amplicons the new probe would detect;
- run the 7-oligo mix `--qc-only` for hairpins and dimers;
- record wet-lab outcomes as `evidence:` entries (USER_GUIDE, "Laboratory evidence per oligo
  variant").

**The tool cannot:**
- compute an MGB Tm (the report says "ΔTm not applicable (MGB)");
- predict Cq, signal height or competition between two probes.

---

## 3. Sequences

The report gives the site variant as `.....T......A` against Camspp-P. The letters are the bases
a perfectly matching probe would carry: base 6 T instead of C (−8), and base 13 A instead of G
(−1). Applying exactly these two changes to Camspp-P gives:

> **Candidate, derived from the record's site variant, not verified:**
> 5′-CTCCA**T**CTCGCG**A**-3′ (13 nt), VIC, MGB-NFQ, same site and strand as Camspp-P.

**How it was derived:**
- From the report's site variant.
- Cross-checked against 5 RefSeq C. fetus 16S records. Each has the sense site
  TCGCGAGATGGAG, whose reverse complement is the candidate.
- It is also an exact match in the type-strain records of C. concisus, C. curvus, C. showae,
  C. hyointestinalis and others (appendix), and of H. cinaedi and H. fennelliae.

**Known weaknesses [evidence from the sequence, consequences are judgement]:**
- **Lower Tm.** GC drops from 10/13 to 8/13. The probe cannot be lengthened in place
  (section 2), so if the vendor's MGB Tm comes out too low, option 1 fails and option 2 remains.
- **Self-complementary 3′ end.** The 3′ end TCGCGA is a 6-nt palindrome, a possible self-dimer
  at the MGB end.

**Still to check before ordering:**
- an alignment of the full C. fetus 16S, every copy, across the complete genomes, plus clinical
  isolates if available;
- the vendor's MGB Tm for both probes (Camspp-P's 55.5 °C is nearest-neighbour without the MGB);
- self-dimer and cross-dimer with the six existing oligos (tool `--qc-only`);
- cross-reactivity in the tool (near neighbours) and in the wet lab (H. cinaedi, H. fennelliae).

The sequence choice is the user's. It must not be added to an assay file without the user's
approval, and it should be labelled "candidate".

---

## 4. Next steps

### In silico, with this tool

1. **Finish coverage.** About 4 more runs; 66,535 assemblies remain. Then quote the final
   C. fetus count, stated as "of the assemblies assessed".
2. **Run the C. jejuni file.** It has not been run yet. The FAM channel must not detect C. fetus
   and must be unaffected by a change in VIC.
3. **If option 1 goes ahead**, and only after the user approves the sequence:
   - make a separate assay file with Camspp-P and the candidate in the VIC channel;
   - full run, compared with the current run: species detected, Helicobacter/Arcobacter
     amplicons now detected (expect H. cinaedi/H. fennelliae if amplified);
   - mix `--qc-only` with 7 oligos.
4. **After the wet lab:** add `evidence:` entries.
   - Use the variant exactly as the report writes it, e.g. Camspp-P `.....T......A`, outcome
     `detected` or `not_detected`, with the lab report number.
   - Note: the tool then applies that outcome to every genome with that probe variant, including
     C. concisus and C. hyointestinalis.

### Wet lab

**Strains:**
- *C. fetus* subsp. *fetus*: the strain ATCC 27374 behind the RefSeq records above;
- *C. fetus* subsp. *venerealis* NCTC 10354 / ATCC 19438;
- optional: subsp. *testudinum*;
- 2–3 clinical C. fetus isolates, for example from a reference laboratory or EQA;
- comparator: C. jejuni and C. coli at the same genome-copy input.
- Confirm the identity of every strain (MALDI-TOF or 16S sequencing). Record the source and the
  passage.

**Experiments:**
- **E1. Current duplex, standard program.**
  - 10-fold dilutions of quantified genomic DNA (genome equivalents), at least 5 logs, in
    triplicate.
  - Record VIC Cq, end-point ΔRn and curve shape. Check that FAM stays negative.
  - Compare ΔCq and ΔRn with C. jejuni.
- **E2. Separate primer failure from probe failure.**
  - Run the same reactions with SYBR Green and a melt curve, or put the product on a gel
    (66 bp).
  - "Amplified but no VIC" confirms the probe as the cause.
- **E3. If E1 shows detection:** test near the C. jejuni LoD (hit rate) and spiked into stool
  matrix. Detection only at high load is not adequate for stool use.
- **E4. If option 1 goes ahead:**
  - probe-ratio titration;
  - LoD for C. jejuni and C. coli: no loss allowed against the current assay;
  - LoD for C. fetus;
  - exclusivity: H. cinaedi, H. fennelliae, H. pullorum, H. winghamensis (already a probe
    detector), A. butzleri, A. cryaerophilus, at high load;
  - characterise C. concisus, C. curvus, C. showae, C. hyointestinalis and C. ureolyticus, so the
    report comment is factual;
  - FAM unaffected, no crosstalk;
  - precision;
  - retrospective clinical samples: positives and negatives.
- **Acceptance criteria:** set them in advance, under the lab's validation procedure.

### What to record in the validation file

**The in silico finding:**
- run ID `…20261209T010748Z-abede4ab`, tool v2.3.0, commit a5b77df, inputs hash;
- coverage incomplete: 100,000 of 166,584;
- 386 C. fetus genomes, 11 of them complete;
- the exact site variant;
- the class basis: R9, with the 2-mismatch rule expert judgement;
- the required statement that in silico analysis does not replace validation;
- this advisor's RefSeq cross-check (appendix), labelled as a sample of reference records.

**The decision:**
- the user's requirement ("C. fetus should be detected");
- the option chosen and why;
- the species knowingly gained or not covered, including the C. concisus group and
  C. ureolyticus.

**Wet-lab records:**
- strains with collection numbers, how identity was confirmed, DNA quantification method;
- instrument, program, reagent and oligo lots, analysis settings (threshold, baseline);
- raw Cq and ΔRn;
- the pre-set acceptance criteria and the result.

**If the assay changes:**
- a change-control record;
- a risk assessment;
- the re-validation plan and report (a laboratory-modified method needs validation under
  ISO 15189);
- the updated SOP and report comments (a limitations statement listing species not detected);
- the IVDR Article 5(5) documentation updated: design, performance data and review of clinical
  experience. Check the current consolidated text and its transitional dates.

**If the gap is accepted, even as an interim measure:**
- a limitation in the intended use and on patient reports: "does not detect C. fetus";
- a pointer to blood culture or MALDI-TOF where C. fetus is suspected.

---

## 5. Recommendation (yes / no)

> **Yes or no:**
> 1. Test the current duplex first with C. fetus subsp. fetus and subsp. venerealis reference
>    strains against C. jejuni at equal DNA input, including a probe-free amplification check
>    (E1–E2).
> 2. If C. fetus is not reliably detected, add a second VIC MGB probe for the C. fetus site.
>    The candidate is derived from the record and not verified; check it first with the tool
>    and the vendor's MGB Tm, then validate it in the wet lab, including H. cinaedi and
>    H. fennelliae. This accepts that the channel will then also detect C. concisus, C. curvus,
>    C. showae and C. hyointestinalis.
>
> If that extra group is **not** acceptable, the answer is "no" to step 2, and the route is a
> separate C. fetus PCR (option 2).

---

## Appendix: the advisor's RefSeq 16S cross-check (2026-12-09)

**Method:**
- NCBI E-utilities esearch/efetch, `<genus>[orgn] AND 33175[BioProject]` (RefSeq 16S
  targeted loci): 87 Campylobacter, 70 Helicobacter, 15 Arcobacter and 10 Aliarcobacter
  records.
- Each oligo was placed by its best gap-free match inside the 66-bp region.
- Mostly one record per type strain: a sample of reference sequences, not the population, and
  not the tool's method.
- Full table: `/tmp/claude-0/-home-user-qpcr-assay-check/11a8236c-4c6b-584c-a5b6-87a742a716a1/scratchpad/advisor6/refseq16s_probe_sites.tsv`

Probe site written as a perfectly matching probe, 5′→3′ (dots = same as Camspp-P
CTCCACCTCGCGG):

| Site | vs Camspp-P | vs candidate | Records (species) |
|---|---|---|---|
| `.............` | perfect | 2 mm | C. jejuni, coli, upsaliensis, lari, helveticus, volucris, cuniculorum and others; **also H. winghamensis, turcicus, canis, bilis, typhlonius, pametensis and others, A. aquimarinus** (primers 3–8 mm) |
| `.....T......A` | −8 C-A, −1 G-T | perfect | **C. fetus (5 records, 3 subspecies)**, concisus, curvus, showae, rectus, hyointestinalis, sputorum, mucosalis, lanienae, iguaniorum, pinnipediorum, canadensis, portucalensis, massiliensis, anatolicus, californiensis; **H. cinaedi, H. fennelliae** (primers 4–7 mm) |
| `.....T..TA..A` / `.....T..T...A` | 4 / 3 mm | 2 / 1 mm (−5 C-A) | C. gracilis, corcagiensis / C. ureolyticus, hominis, peloridis |
| `........T....` / `........T...A` | −5 C-A / −5 C-A, −1 G-T | 3 / 2 mm | C. hepaticus, bilis / C. insulaenigrae |
| `.........A...` | −4 G-T | 3 mm | C. avium |
| `......G..A.C.` or `......A..A.T.` | 3 mm | 5 mm | Arcobacter/Aliarcobacter (incl. A. butzleri, A. cryaerophilus) |
| `......T..A.A.` | 3 mm | 5 mm | H. pylori, H. pullorum |
