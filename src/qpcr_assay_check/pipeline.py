"""Orchestration: turn an assay + configuration into a complete, versioned evaluation record."""

from __future__ import annotations

import hashlib
import json
import logging
import platform
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import primer3

from .config import Config
from .inclusivity.models import InclusivityResult
from .models import Assay, Status
from .oligo.qc import TM_UNRELIABLE_TOKENS, run_oligo_qc
from .provenance import tool_info
from .results import OligoDesignSource, OverallResult, QCReport, RunResult, SectionResult
from .search.orchestrate import SearchOutcome
from .search.planner import HUMAN_TAXID
from .specificity.duplex import site_duplex
from .specificity.models import SiteResult, SpecificityResult
from .specificity.variants import TmContext, VariantSummary, build_variant_summary
from .taxonomy.exclusivity import ExclusivityResult, build_exclusivity
from .taxonomy.plan import OrganismListResolution
from .taxonomy.rollup import TaxonCount
from .variants.exhaustive import channel_verdict, channels_shown
from .variants.models import ExhaustiveCoverage
from .verdict import REVIEW_STATUS, STATUS_LABEL, Verdict, combine, exit_code, verdict_from_status

log = logging.getLogger(__name__)


def inputs_hash(assay: Assay, cfg: Config) -> str:
    """SHA-256 over the canonical JSON of the assay definition and the effective config."""
    # Operational settings (timeouts, cache location, report options) do not change the science,
    # so they must not change the hash that identifies "the same evaluation".
    payload = {
        # the assay's own settings are already in the effective config below (where run-budget
        # keys are left out), so they are not hashed twice
        "assay": assay.model_dump(mode="json", exclude={"settings"}),
        "config": cfg.model_dump(
            mode="json",
            exclude={"ncbi": True, "report": True, "variants": {"max_assemblies_per_run"}},
        ),  # fmt: skip
    }
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def oligo_design_hash(assay: Assay, config: dict[str, Any]) -> str:
    """SHA-256 over what the oligo design depends on: the oligos (sequence, role, dye,
    modifications), the reference amplicons, the reaction conditions and the oligo limits. Taken
    from a record's own assay and configuration, so an earlier record can be matched even if it
    predates this hash (user, 2026-11-26)."""
    payload = {
        "oligos": sorted(
            [o.role, o.name, o.sequence.upper(), o.reporter or "", o.quencher or "",
             sorted(o.modifications)]
            for o in assay.oligo_list
        ),
        "reference_amplicons": sorted(r.sequence.upper() for r in assay.reference_amplicons),
        "reaction": config.get("reaction"),
        "thresholds": config.get("thresholds"),
    }  # fmt: skip
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def find_oligo_design(
    assay: Assay, cfg: Config, base_dir: Path
) -> tuple[QCReport, OligoDesignSource] | None:
    """The oligo design of the newest earlier record of this assay whose oligos, reference
    amplicons, reaction conditions and limits are the same (:func:`oligo_design_hash`), with
    the record it was evaluated in; None when there is none. A record that carried it over
    itself names the record it came from."""
    want = oligo_design_hash(assay, cfg.model_dump(mode="json"))
    folder = base_dir / assay.slug
    if not folder.is_dir():
        return None
    for run_dir in sorted((d for d in folder.iterdir() if d.is_dir()), reverse=True):
        path = run_dir / "results.json"
        if not path.is_file():
            continue
        try:
            old = RunResult.model_validate_json(path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:  # an older or damaged record: not usable here
            log.debug("Record %s not read for its oligo design: %s", run_dir.name, exc)
            continue
        if oligo_design_hash(old.assay, old.config) != want:
            continue
        source = old.oligo_design_from or OligoDesignSource(
            run_id=old.run_id, generated_at=old.generated_at,
            version=old.tool.get("version", ""), commit=old.tool.get("git_commit", ""),
        )  # fmt: skip
        return old.oligo_qc, source
    return None


def _inclusivity_title(inclusivity: InclusivityResult | None) -> str:
    if inclusivity is not None and inclusivity.exhaustive:
        if inclusivity.sample_scheme.startswith("Every NCBI Nucleotide record"):
            return "Inclusivity across the intended target (all Nucleotide records)"
        return "Inclusivity across the intended target (all genome assemblies)"
    return "Inclusivity across the intended target (sampled)"


def _unsearched_tiers(cfg: Config, outcome: SearchOutcome | None) -> list[str]:
    """Configured off-target tiers no search of this run covered (the out-of-scope tier is
    information only and never counts)."""
    from .specificity.findings import unsearched_tiers

    seen = {r.tier for r in outcome.searches} if outcome is not None else set()
    return unsearched_tiers(cfg.specificity, seen)


def _rationale(qc_findings: list[str], not_evaluated: list[str]) -> list[str]:
    lines = list(qc_findings)
    if not_evaluated:
        lines.append("Not evaluated: " + "; ".join(not_evaluated) + ".")
    return lines


def evaluate(
    assay: Assay,
    cfg: Config,
    *,
    qc_only: bool = False,
    now: datetime | None = None,
    specificity: SpecificityResult | None = None,
    search_outcome: SearchOutcome | None = None,
    organism_resolution: OrganismListResolution | None = None,
    taxonomy_breakdown: list[TaxonCount] | None = None,
    taxon_species: dict[int, str] | None = None,
    taxon_ancestors: dict[int, set[int]] | None = None,
    inclusivity: InclusivityResult | None = None,
    target_sites: list[SiteResult] | None = None,
    variant_coverage: ExhaustiveCoverage | None = None,
    release_dates: dict[str, str] | None = None,
    variant_note: str | None = None,
    oligo_design: tuple[QCReport, OligoDesignSource] | None = None,
) -> RunResult:
    """Run every analysis that exists in this version and assemble the evaluation record.

    ``oligo_design``: the oligo design of an earlier record with the same oligos, reaction
    conditions and limits (:func:`find_oligo_design`), carried over instead of evaluated."""
    now = (now or datetime.now(UTC)).astimezone(UTC).replace(microsecond=0)
    digest = inputs_hash(assay, cfg)
    qc = oligo_design[0] if oligo_design is not None else run_oligo_qc(assay, cfg)

    findings = [
        f"{c.name}: {c.message}"
        for c in qc.checks
        if c.status in (Status.FAIL, Status.WARN) and c.message
    ]
    findings += [
        f"{s.label}: structure with Tm {s.tm_c:.1f} °C at {s.temp_c:g} °C "
        f"({'outside the limit' if s.status is Status.FAIL else 'outside the preferred range'})."
        for s in qc.structures
        if s.status in (Status.FAIL, Status.WARN) and s.tm_c is not None
    ]

    sections = [
        SectionResult(
            key="oligo_qc",
            title="Oligo quality control",
            state="evaluated",
            verdict=verdict_from_status(qc.status),
            note=(
                f"{sum(c.status is Status.FAIL for c in qc.checks)} outside the limit and "
                f"{sum(c.status is Status.WARN for c in qc.checks)} outside the preferred range "
                f"among {len(qc.checks)} checks; "
                f"{sum(s.status is Status.FAIL for s in qc.structures)} outside the limit and "
                f"{sum(s.status is Status.WARN for s in qc.structures)} outside the preferred "
                f"range among {len(qc.structures)} hairpin and dimer calculations."
                + (
                    f" Carried over from record {oligo_design[1].run_id} "
                    f"({oligo_design[1].generated_at[:10]}): the oligos, reaction conditions "
                    "and limits are unchanged."
                    if oligo_design is not None
                    else ""
                )
            ),
        )
    ]
    exclusivity: ExclusivityResult | None = None
    variant_summary: VariantSummary | None = None
    human_not_searched = search_outcome is not None and not any(
        HUMAN_TAXID in r.taxids for r in search_outcome.searches if r.tier != "target"
    )
    if specificity is not None:
        if target_sites is not None:
            variant_summary = build_variant_summary(
                target_sites,
                assay,
                release_dates=release_dates,
                coverage=variant_coverage,
                duplex=site_duplex(cfg.reaction),
                tm=TmContext(
                    annealing_c=cfg.reaction.annealing_temp_C,
                    not_modelled={
                        o.name: o.declared_modifications(TM_UNRELIABLE_TOKENS)
                        for o in assay.oligo_list
                        if o.declared_modifications(TM_UNRELIABLE_TOKENS)
                    },
                ),
            )
        n = specificity.n_sites
        sections.append(
            SectionResult(
                key="specificity",
                title="Specificity: off-target primer and probe sites",
                state="evaluated",
                verdict=specificity.verdict_sites,
                note=(
                    f"{n.get('critical', 0)} critical and {n.get('warning', 0)} warning sites; "
                    f"{specificity.n_fetched} sequence windows used, "
                    f"{specificity.n_fetch_failed} could not be fetched."
                    + (" Human background was not searched." if human_not_searched else "")
                ),
            )
        )
        sections.append(
            SectionResult(
                key="amplicon_prediction",
                title="Predicted off-target amplicons",
                state="evaluated",
                verdict=specificity.verdict_amplicons,
                note=f"{len(specificity.amplicons)} predicted amplicon(s).",
            )
        )
        tier_searched = bool(search_outcome) and any(
            r.tier == "exclusivity" for r in search_outcome.searches
        )
        exclusivity = build_exclusivity(
            organism_resolution,
            specificity.sites,
            specificity.amplicons,
            cfg.specificity.severity,
            tier_searched=tier_searched,
            target_taxid=assay.target.taxid,
            taxon_species=taxon_species,
            taxon_ancestors=taxon_ancestors,
            tier_of=(
                {t: r.tier for r in search_outcome.searches for t in r.taxids}
                if search_outcome
                else None
            ),
        )
        n_hit = sum(1 for r in exclusivity.rows if r.n_sites)
        note = f"{exclusivity.n_resolved}/{exclusivity.n_organisms} organism name(s) resolved"
        note += f"; {n_hit} had at least one relevant hit." if exclusivity.n_resolved else "."
        if exclusivity.unresolved:
            note += f" {len(exclusivity.unresolved)} name(s) not resolved (see rationale)."
        n_target = sum(1 for r in exclusivity.rows if r.is_target)
        if n_target:
            note += (
                f" {n_target} name(s) are the assay's own intended target and were excluded "
                "from this search."
            )
        if not tier_searched:
            note = "The exclusivity tier was not searched in this run."
        sections.append(
            SectionResult(
                key="exclusivity",
                title="Exclusivity against the clinical organism list",
                state="evaluated",
                verdict=exclusivity.verdict,
                note=note,
            )
        )
    else:
        for key, title in (
            ("specificity", "Specificity: off-target primer and probe sites"),
            ("amplicon_prediction", "Predicted off-target amplicons"),
            ("exclusivity", "Exclusivity against the clinical organism list"),
        ):
            sections.append(
                SectionResult(
                    key=key,
                    title=title,
                    state="skipped",
                    verdict=None,
                    note="Skipped (--qc-only)." if qc_only else "No search results were supplied.",
                )
            )
    if inclusivity is not None and inclusivity.exhaustive and channels_shown(variant_coverage):
        # every channel counts (overhaul step 6): the inclusivity status is the worst of the
        # whole-assay figure and each channel's own (e.g. an L. pneumophila channel next to a
        # genus channel); never better than before
        complete = variant_coverage.complete  # type: ignore[union-attr]
        judged = [(r, *channel_verdict(r, cfg.inclusivity, complete))
                  for r in variant_coverage.channel_results]  # type: ignore[union-attr]  # fmt: skip
        levels = {"all": inclusivity.verdict, **{r.name: v for r, v, _w in judged}}
        worst = combine(levels, list(levels))
        lines = [f"Channel {r.name}: {why}" for r, v, why in judged if v is not Verdict.PASS]
        if worst is not inclusivity.verdict or lines:
            inclusivity = inclusivity.model_copy(
                update={"verdict": worst, "rationale": [*inclusivity.rationale, *lines]}
            )
    if (
        inclusivity is not None
        and inclusivity.exhaustive
        and variant_coverage is not None
        and not variant_coverage.complete
    ):
        # not every genome assessed yet: missing evidence is never "no flags" (code review,
        # 2026-09-27), so a PASS waits here. A crossed limit is held back in exhaustive.hold_back,
        # which has the limits to name in its sentence; here only the counts are added. This
        # runs after the channels, because a channel can raise the verdict and the last clause
        # follows the verdict the section ends with (code review, 2026-10-08).
        c = variant_coverage
        left = c.listed_total - c.assessed_total - c.unavailable
        what = "records" if c.source == "blast_partitioned" else "assemblies"
        verdict = Verdict.INCOMPLETE if inclusivity.verdict is Verdict.PASS else inclusivity.verdict
        tail = (
            "the status stays Incomplete until they are."
            if verdict is Verdict.INCOMPLETE
            else "the figures are from the ones assessed."
        )
        lines = []
        if left > 0 or not c.listing_complete:
            lines.append(
                f"{max(left, 0):,} of {c.listed_total:,} listed {what} "
                f"not assessed yet (run again to continue): {tail}"
            )
        if c.too_many_unavailable:
            lines.append(
                f"{c.unavailable:,} of {c.listed_total:,} listed {what} "
                f"({100.0 * c.unavailable / c.listed_total:.1f}%) could not be downloaded, more "
                f"than {c.unavailable_limit_percent:g}% (inclusivity.max_undetermined_percent): "
                f"{tail}"
            )
        rationale = list(inclusivity.rationale)
        old = f" Status: {STATUS_LABEL[inclusivity.verdict]}."
        if verdict is not inclusivity.verdict and rationale and rationale[0].endswith(old):
            # the first line names the status the section ends with, not the one before the
            # coverage was taken into account (design review, 2026-12-24: "Status: No flags"
            # under an Incomplete section)
            rationale[0] = rationale[0][: -len(old)] + (
                f" Status: {STATUS_LABEL[verdict]} (no limit crossed in the {what} assessed "
                f"so far; {max(left, 0):,} still to assess)."
            )
        inclusivity = inclusivity.model_copy(
            update={"verdict": verdict, "rationale": [*rationale, *lines]}
        )
    if inclusivity is not None:
        note = (
            inclusivity.sample_scheme
            if inclusivity.tier_searched
            else "The target tier was not searched in this run."
        )
        sections.append(
            SectionResult(
                key="inclusivity",
                title=_inclusivity_title(inclusivity),
                state="evaluated",
                verdict=inclusivity.verdict,
                note=note,
            )
        )
    else:
        sections.append(
            SectionResult(
                key="inclusivity",
                title=_inclusivity_title(inclusivity),
                state="skipped",
                verdict=None,
                note="Skipped (--qc-only)."
                if qc_only
                else f"Not assessed: {variant_note}"
                if variant_note
                else "No search results were supplied.",
            )
        )
    required = ["oligo_qc"] if qc_only else [s.key for s in sections]
    by_key: dict[str, Verdict | None] = {s.key: s.verdict for s in sections}
    verdict = combine(by_key, required)
    unsearched = _unsearched_tiers(cfg, search_outcome) if specificity is not None else []
    gaps = list(unsearched)
    if human_not_searched:
        gaps.append("human background (taxid 9606)")
    if verdict in (Verdict.PASS, Verdict.WARN) and gaps:
        # missing evidence never reads as no flags (whole-project review, 2026-11-17, P2), and it
        # outranks Review as every other gap does (tiers review 2026-11-20, F7): a configured
        # off-target tier that was not searched holds the run at Incomplete unless a limit is
        # exceeded
        verdict = Verdict.INCOMPLETE
    not_evaluated = [s.title for s in sections if s.key in required and s.verdict is None]

    if specificity is not None:
        findings += [
            f"Specificity: {f.message}"
            for f in specificity.findings
            if f.severity in ("FAIL", "INCOMPLETE", "WARN")
        ]
    if variant_coverage is not None and not variant_coverage.complete:
        c = variant_coverage
        findings.append(
            f"Variant analysis: {c.assessed_total:,} of {c.listed_total:,} "
            f"{'Nucleotide records' if c.source == 'blast_partitioned' else 'genome assemblies'} "
            f"of the target assessed so far (at most {c.budget_per_run:,} new ones per run, newest "
            "first). "
            "Run again to continue; the variant tables and inclusivity cover only the assessed "
            f"{'records' if c.source == 'blast_partitioned' else 'assemblies'} until then."
        )
    if variant_coverage is not None and variant_coverage.unavailable:
        c = variant_coverage
        one = c.unavailable == 1
        what = (
            ("record" if one else "records") if c.source == "blast_partitioned"
            else ("assembly" if one else "assemblies")
        )  # fmt: skip
        findings.append(
            f"Variant analysis: {c.unavailable} {what} "
            "could not be downloaded after repeated attempts and are left out (tried again on "
            f"each run; e.g. {', '.join(c.unavailable_examples[:5])})."
        )
    if variant_coverage is not None and variant_coverage.not_listed_now:
        c = variant_coverage
        one = c.not_listed_now == 1
        what = (
            ("record" if one else "records") if c.source == "blast_partitioned"
            else ("assembly" if one else "assemblies")
        )  # fmt: skip
        findings.append(
            f"Variant analysis: {c.not_listed_now} stored {what} "
            f"{'is' if one else 'are'} no longer listed by NCBI under the current filters "
            "(withdrawn, replaced, or outside variants.nucleotide_query) and "
            f"{'is' if one else 'are'} left out of the figures (e.g. "
            f"{', '.join(c.not_listed_examples[:5])})."
        )
    if (
        variant_coverage is not None
        and variant_coverage.target_on_plasmid
        and variant_coverage.not_found_with_plasmid
    ):
        c = variant_coverage
        findings.append(
            f"Variant analysis: {c.not_found_with_plasmid} genome assembl"
            f"{'y contains' if c.not_found_with_plasmid == 1 else 'ies contain'} plasmid "
            "sequence but not the target region (e.g. "
            f"{', '.join(c.not_found_with_plasmid_examples[:5])}). The target lies on a plasmid, "
            "so this may be a deletion that the assay would miss (as with the Swedish nvCT "
            "variant), or an incomplete plasmid assembly: review these records."
        )
    if variant_note:
        findings.append(f"Variant analysis: {variant_note}")
    if unsearched:
        findings.append(
            "Specificity: configured off-target tier(s) not searched in this run: "
            f"{', '.join(unsearched)}. No flags needs every configured tier: give the assay the "
            "taxa (e.g. near_neighbour_taxids), or waive the tier with a reason "
            "(specificity.tier_waivers, e.g. in the assay's settings) if another tier covers "
            "those organisms. Leaving it out of 'specificity.off_target_tiers' does the same "
            "without a reason in the record."
        )
    if human_not_searched:
        findings.append(
            f"Human background: no search in this run covered human (taxid {HUMAN_TAXID}), so "
            "off-target binding to human DNA was not evaluated. Add 9606 to "
            "'search.background_taxids' to include it."
        )
    if exclusivity is not None and exclusivity.unresolved:
        names = ", ".join(r.name for r in exclusivity.unresolved[:10])
        n_more = len(exclusivity.unresolved) - 10
        more = f" (+{n_more} more)" if n_more > 0 else ""
        findings.append(
            f"Exclusivity: {len(exclusivity.unresolved)} organism-list name(s) did not resolve to "
            f"exactly one taxonomy ID and were not searched: {names}{more}. Review the organism "
            "list; never guessed."
        )
    if inclusivity is not None and inclusivity.verdict is not Verdict.PASS:
        findings += [f"Inclusivity: {line}" for line in inclusivity.rationale]
    lna = [
        o.name
        for o in assay.by_role("probe")
        if "LNA" in o.declared_modifications(TM_UNRELIABLE_TOKENS) and not o.has_mgb()
    ]
    if lna and (inclusivity is not None or target_sites is not None):
        # no rule exists for LNA probes (whole-project review, 2026-11-17, P5): say so
        findings.append(
            f"Probe grading: {', '.join(lna)} carries LNA and is graded with the rules for "
            "unmodified probes, as no rule for LNA probes exists here. LNA is used to raise the "
            "Tm and the mismatch discrimination, so these classes may be too lenient; a wet-lab "
            "check decides."
        )
    if not findings and verdict is Verdict.PASS:
        findings = ["No oligo QC check was outside the preferred range or the limit."]
    overall = OverallResult(
        review_status=REVIEW_STATUS[verdict],
        verdict=verdict,
        exit_code=exit_code(verdict),
        rationale=_rationale(findings, not_evaluated),
        required_sections=required,
    )

    return RunResult(
        tool=tool_info(),
        run_id=f"{assay.slug}-{now:%Y%m%dT%H%M%SZ}-{digest[:8]}",
        generated_at=now.isoformat().replace("+00:00", "Z"),
        inputs_hash=digest,
        mode="qc-only" if qc_only else "full",
        network_used=search_outcome is not None,
        environment={
            "python": platform.python_version(),
            "platform": platform.platform(),
            "primer3-py": getattr(primer3, "__version__", "unknown"),
        },
        assay=assay,
        config=cfg.model_dump(mode="json"),
        oligo_qc=qc,
        oligo_design_hash=oligo_design_hash(assay, cfg.model_dump(mode="json")),
        oligo_design_from=oligo_design[1] if oligo_design is not None else None,
        specificity=specificity,
        exclusivity=exclusivity,
        taxonomy_breakdown=taxonomy_breakdown or [],
        variant_summary=variant_summary,
        inclusivity=inclusivity,
        search=search_outcome.model_dump(mode="json") if search_outcome else None,
        sections=sections,
        overall=overall,
    )


def write_outputs(result: RunResult, base_dir: Path, cfg: Config) -> Path:
    """Write results.json, report.html and results.xlsx; return the run directory."""
    from .report.html import render_report
    from .report.tsv import write_hits_tsv
    from .report.xlsx import write_workbook

    parent = base_dir / result.assay.slug
    parent.mkdir(parents=True, exist_ok=True)
    run_dir = parent / result.run_id
    for attempt in range(2, 100):  # never overwrite an existing evaluation record
        try:
            run_dir.mkdir()
            break
        except FileExistsError:
            run_dir = parent / f"{result.run_id}-{attempt}"
    else:  # pragma: no cover - would need ~100 runs in one second
        raise RuntimeError(f"could not create a unique run directory under {parent}")
    (run_dir / "results.json").write_text(result.model_dump_json(indent=2), encoding="utf-8")
    (run_dir / "report.html").write_text(render_report(result, cfg), encoding="utf-8")
    write_workbook(result, run_dir / "results.xlsx", cfg)
    if result.specificity is not None:
        write_hits_tsv(result, run_dir / "hits.tsv")
    log.info("Wrote evaluation record to %s", run_dir)
    return run_dir
