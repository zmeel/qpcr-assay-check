"""The summary at the top of the report: one table row per thing that was checked.

The tool re-checks an assay that is in use; it does not pass or fail it (user decision
2026-09-27, advisor subagent). So the report opens with what was checked, what was found (in
numbers), and whether a limit the laboratory configured
was crossed, instead of one verdict word above a list of sentences.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any

from ..config import Config
from ..inclusivity.models import (
    FragmentWindow,
    fragment_window,
    status_last_year,
    status_years,
)
from ..results import RunResult
from ..variants.exhaustive import channel_verdict, channels_shown
from ..verdict import STATUS_LABEL, Verdict
from . import figures
from .grouping import gap_text, share, tier_name

_SEVERITY = {"FAIL": Verdict.FAIL, "INCOMPLETE": Verdict.INCOMPLETE, "WARN": Verdict.WARN}
_RANK = {Verdict.PASS: 0, Verdict.WARN: 1, Verdict.INCOMPLETE: 2, Verdict.FAIL: 3}


@dataclass
class SummaryRow:
    """One row of the "What was checked" table."""

    check: str
    scope: str
    result: str
    css: str  # chip class suffix: PASS, WARN, FAIL, INCOMPLETE or INFO
    label: str
    reason: str = ""
    anchor: str = ""
    figure: str = ""  # which small figure the row shows: tm, window, coverage or tier:<tier>
    brief: str = ""  # the sign-off's line for a row that needs review (empty: check + reason)


def _fig(key: str, row: SummaryRow) -> SummaryRow:
    """The row with its small figure."""
    row.figure = key
    return row


def _worst(levels: list[Verdict]) -> Verdict:
    return max(levels, key=_RANK.__getitem__) if levels else Verdict.PASS


def _row(
    check: str,
    scope: str,
    result: str,
    level: Verdict | None,
    reason: str = "",
    anchor: str = "",
    *,
    label: str | None = None,
) -> SummaryRow:
    if level is None:
        return SummaryRow(
            check, scope, result, "INCOMPLETE", label or "Not assessed", reason, anchor
        )
    return SummaryRow(
        check, scope, result, level.value, label or STATUS_LABEL[level], reason, anchor
    )


SHORT_CELL = 3  # names in the oligo-design status cell before it only counts them


_KIND = {"forward": ("Forward primer", "Forward"), "reverse": ("Reverse primer", "Reverse"),
         "probe": ("Probe", "Probe")}  # fmt: skip


def grouped_checks(qc: Any, checks: list[Any]) -> str:
    """Checks named once per kind, with their oligos: "Tm (infa_fwd); longest single-base run
    (infa_probe1, infa_probe2)" instead of the oligo repeated before each (user, 2026-11-27: the
    influenza A sign-off line ran to three lines and pushed the decision box to page 3)."""
    oligos = {o.name or o.role: o for o in qc.oligos}
    groups: dict[str, list[str]] = {}
    for c in checks:
        o = oligos.get(c.subject)
        label, who = c.name, ""
        if o is not None:
            name = o.name if o.name and o.name != o.role else ""
            long, short = _KIND.get(o.role, (o.role.capitalize(), o.role.capitalize()))
            for prefix in (f"{long} {name}", f"{short} {name}", long, short):
                if prefix.strip() and c.name.startswith(prefix.strip() + " "):
                    label, who = c.name[len(prefix.strip()) + 1 :], name or o.role
                    break
        names = groups.setdefault(label, [])
        if who and who not in names:
            names.append(who)
    return "; ".join(
        f"{label} ({', '.join(who)})" if who else label for label, who in groups.items()
    )


def _share_of(n: int, total: int) -> str:
    """A share as in the report tables, with the count below 1% (influenza A, 2026-11-26: 18
    records printed as "0.0% likely failure")."""
    value = 100.0 * n / total if total else 0.0
    return share(value) if n == 0 or value >= 1 else f"{share(value)} ({n:,})"


def _plural(n: int, one: str, many: str | None = None) -> str:
    return f"{n:,} {one if n == 1 else (many or one + 's')}"


def _qc_row(result: RunResult) -> SummaryRow:
    qc = result.oligo_qc
    fail = [c for c in qc.checks if c.status.value == "FAIL"]
    warn = [c for c in qc.checks if c.status.value == "WARN"]
    flagged = [s for s in qc.structures if s.status.value in ("WARN", "FAIL")]
    res = (
        f"{len(fail)} outside the limit, {len(warn)} outside the preferred range; "
        f"{len(flagged)} of {len(qc.structures)} hairpins and dimers flagged"
    )
    # names only: the values and the limit stand in the findings that need a decision (third
    # report review, 2026-11-25: the status cell repeated them)
    reason = "; ".join(c.name for c in fail or warn)
    if not reason and flagged:
        reason = "; ".join(s.label for s in flagged)
    brief = ""
    if fail or warn:
        reason = ("outside the limit: " if fail else "outside the preferred range: ") + reason
        if len(fail or warn) > SHORT_CELL:
            # the names go to the sign-off list only (influenza A, 2026-11-26: eight names made
            # the status cell the tallest row of Part A)
            brief = (
                "Oligo design, "
                + ("outside the limit: " if fail else "outside the preferred range: ")
                + grouped_checks(qc, fail or warn)
            )
            reason = (f"{len(fail or warn)} checks "
                      + ("outside the limit" if fail else "outside the preferred range")
                      + ", named under Findings that need a decision")  # fmt: skip
    section = next(s for s in result.sections if s.key == "oligo_qc")
    row = _fig(
        "tm",
        _row(
            "Oligo design (Tm, GC, runs, hairpins, dimers)",
            f"{_plural(len(qc.oligos), 'oligo')}, {len(qc.checks)} checks"
            + (
                f"; carried over from the record of {result.oligo_design_from.generated_at[:10]}"
                if result.oligo_design_from
                else ""
            ),
            res,
            section.verdict,
            reason,
            "oligo-qc",
        ),
    )
    row.brief = brief
    return row


def _tier_rows(result: RunResult, cfg: Config, overview: list[Any]) -> list[SummaryRow]:
    spec = result.specificity
    if spec is None:
        section = next(s for s in result.sections if s.key == "specificity")
        return [_row("Off-target specificity", "–", section.note, None, "", "specificity")]
    rows: list[SummaryRow] = []
    for t in overview:
        marker = f"Tier '{t.tier}'"
        levels = [
            _SEVERITY[f.severity]
            for f in spec.findings
            if f.severity in _SEVERITY and marker in f.message
        ]
        tier_amps = [a for a in spec.amplicons if a.tier == t.tier]
        # the example comes from the species with the most amplicons the probe detects (second
        # design review, 2026-12-24: a species with 1 amplicon stood for 59 detected)
        per_species = Counter(
            figures.species_name(a.organism or "unknown")
            for a in tier_amps
            if a.classification == "likely_detected"
        )
        amps = sorted(
            tier_amps,
            key=lambda a: (
                a.classification != "likely_detected",
                -per_species.get(figures.species_name(a.organism or "unknown"), 0),
                a.length,
            ),
        )
        primer = [s for s in spec.sites if s.tier == t.tier and s.role != "probe"]
        crit = sum(s.level == "critical" for s in primer)
        warn = sum(s.level == "warning" for s in primer)
        # one count basis on paper (third report review, 2026-11-25): the tier table's primer
        # sites without an amplicon, read from the findings; a record made before warning
        # sites were split by amplicon keeps the old totals and words
        mine = [f for f in spec.findings if f.tier == t.tier]
        split = {"primer_critical_no_product", "primer_critical_product",
                 "primer_warning_no_product", "primer_warning_product"}  # fmt: skip
        old_record = any(f.kind == "primer_warning" for f in mine) or (
            primer and not any(f.kind in split for f in mine)
        )  # made before the site findings carried their kind
        if not old_record:
            crit_no = sum(f.count for f in mine if f.kind == "primer_critical_no_product")
            warn_no = sum(f.count for f in mine if f.kind == "primer_warning_no_product")
            sites = f"{crit_no:,} critical / {warn_no:,} warning primer sites without amplicon"
        else:
            crit_no, warn_no = crit, warn
            sites = f"{crit:,} critical and {warn:,} warning primer sites"
        if t.products:
            seen = "none" if not t.detected else f"{t.detected:,}"
            amps_txt = f"{_plural(t.products, 'amplicon')}, {seen} detected by the probe"
        else:
            amps_txt = "no amplicon"
        res = f"{amps_txt}; {sites}"
        scope = _plural(t.n_taxa, "taxon", "taxa")
        if t.tier == "exclusivity" and result.exclusivity is not None:
            e = result.exclusivity
            scope = f"{e.n_resolved} of {_plural(e.n_organisms, 'organism name')} resolved"
            if e.verdict is not Verdict.PASS:
                levels.append(e.verdict)
        if t.incomplete:  # the saturation finding itself sets the level (tier marker)
            scope += f"; hit list incomplete for {', '.join(t.incomplete)}"
        status = Verdict.PASS if t.tier == "out_of_scope" else _worst(levels)
        # the reason says why the row has its status (third report review): an Incomplete row
        # names its gap, a row with amplicons its closest one, else the closest primer site
        gaps: dict[str, list[str]] = {}
        for f in mine:
            if f.short and f.severity == "INCOMPLETE":
                gaps.setdefault(f.short, []).extend([f.about] if f.about else [])
        reason = ""
        if status is Verdict.INCOMPLETE and gaps:
            reason = "; ".join(gap_text(short, about) for short, about in gaps.items())
        elif amps:
            a = amps[0]
            n_sp = per_species.get(figures.species_name(a.organism or "unknown"), 0)
            reason = (
                f"amplicon {a.length} bp on {a.accession} ({a.organism or 'unknown'}"
                + (f"; {n_sp:,} detected in this species" if n_sp > 1 else "")
                + ")"
            )
            if len(amps) > 1:
                reason += f" and {len(amps) - 1:,} more"
        elif crit_no or warn_no:
            x = figures.closest_by_tier(spec.sites).get(t.tier)
            if x is not None:
                gap = f", {x.n_gap} gap{'s' if x.n_gap != 1 else ''}" if x.n_gap else ""
                reason = (
                    f"closest primer site: {x.role}, {x.n_mismatch} mm{gap}, "
                    f"{x.clean_3prime_nt} clean 3′ ({x.organism or 'unknown organism'})"
                )
        info = t.tier == "out_of_scope"
        # the sign-off's short line (user, 2026-11-25: "amplicon 166 bp on AF141854.1 (...) and
        # 633 more (details in Part B)" wrapped, and the decision box went to a third page)
        brief = f"Specificity, {t.title}: {res if not t.products else amps_txt}"
        rows.append(
            _fig(
                f"tier:{t.tier}",
                _row(
                    f"Off-target: {t.title}",
                    scope,
                    res,
                    status,
                    reason,
                    "specificity",
                    label="Information only" if info else None,
                ),
            )
        )
        rows[-1].brief = brief
        if info:
            rows[-1].css = "INFO"
    searched = {t.tier for t in overview}
    for tier in cfg.specificity.off_target_tiers:
        if tier in searched:
            continue
        why = cfg.specificity.tier_waivers.get(tier)
        if why:
            rows.append(
                _row(f"Off-target: {tier_name(tier)}", "configured tier, waived",
                     f"not searched: {why}", Verdict.PASS, "", "specificity", label="Waived")
            )  # fmt: skip
            rows[-1].css = "INFO"
            continue
        rows.append(
            _row(
                f"Off-target: {tier_name(tier)}",
                "configured tier",
                "not searched in this run",
                None,
                "",
                "specificity",
            )
        )
    return rows


def _undetermined_parts(w: FragmentWindow) -> str:
    """What the undetermined genomes of the window are, as the rationale names them."""
    parts = [
        f"{n:,} {label}"
        for n, label in (
            (w.unassembled, "possibly unassembled"),
            (w.from_parts, "detectable from parts"),
            (w.unjudged, "cut or hidden by N"),
        )
        if n
    ]
    # short (second design review, 2026-12-24: the row's height pushed the sign-off to a third
    # page); the full wording is in the rationale, Part B
    return ": " + ", ".join(parts) if parts else ""


def _inclusivity_row(result: RunResult, cfg: Config) -> SummaryRow:
    inc = result.inclusivity
    section = next(s for s in result.sections if s.key == "inclusivity")
    if inc is None or not inc.tier_searched:
        return _row("Target detection", "–", section.note, None, "", "inclusivity")
    rules = cfg.inclusivity
    w = fragment_window(status_years(inc), rules.verdict_window_years, status_last_year(inc))
    if not inc.exhaustive or w is None or w.percent is None:
        res = inc.rationale[0] if inc.rationale else section.note
        return _row(
            "Target detection (inclusivity)" if inc.exhaustive else "Target detection (sampled)",
            "whole fragment, no genome with the region yet"
            if inc.exhaustive
            else "per oligo and year",
            res,
            inc.verdict,
            "",
            "inclusivity",
        )
    what = "records" if inc.sample_scheme.startswith("Every NCBI Nucleotide record") else "genomes"
    pct = w.percent
    # plain shares that add up (third report review, 2026-11-25); the distinct-pattern figure
    # stays in Part B
    res = (
        f"{pct:.1f}% detectable, {_share_of(w.at_risk, w.n)} at risk, "
        f"{_share_of(w.not_detected, w.n)} likely failure"
    )
    alt = inc.bulge_alternative
    if alt is not None and abs(alt - pct) >= 0.05:
        res += (f"; {alt:.1f}% if single-base run-length differences were "
                f"{'not tolerated' if inc.bulges_tolerated else 'tolerated'}")  # fmt: skip
    by_collection = inc.status_axis == "collection"
    done = "collected" if by_collection else "released"
    scope = (
        f"whole fragment, {w.n:,} {what} {done} {w.first}–{w.last} "
        f"({w.undetermined:,} undetermined, not counted" + _undetermined_parts(w) + ")"
    )
    # the whole fragment's own status; a worse section status comes from a channel
    year_word = "collection" if by_collection else "release"
    year_below = any(line.startswith(f"{year_word.capitalize()} year ") for line in inc.rationale)
    if pct < rules.fail_below_percent:
        own = Verdict.FAIL
    elif pct < rules.warn_below_percent or year_below:
        own = Verdict.WARN
    else:
        own = Verdict.PASS
    channel = next((line for line in inc.rationale if line.startswith("Channel ")), "")
    if inc.verdict in (Verdict.FAIL, Verdict.WARN) and own is not inc.verdict and channel:
        reason = channel
    elif inc.verdict is Verdict.FAIL:
        reason = f"below your limit of {rules.fail_below_percent:g}% detectable"
    elif inc.verdict is Verdict.WARN:
        reason = (
            f"below your review limit of {rules.warn_below_percent:g}% detectable"
            if pct < rules.warn_below_percent
            else f"a single {year_word} year below {rules.fail_below_percent:g}%"
        )
    elif inc.verdict is Verdict.INCOMPLETE:
        # the hold-back while coverage is incomplete says what the limit would have made it, so
        # the reviewer sees the warning without a filed Review or Exceeds limit (user 2026-10-07)
        reason = next(
            (line for line in inc.rationale if "held back while genomes are still" in line),
            next(
                (line for line in inc.rationale if "not assessed yet (run again" in line),
                inc.rationale[0] if inc.rationale else "",
            ),
        )
    else:
        reason = ""
    return _fig(
        "window",
        _row("Target detection (inclusivity)", scope, res, inc.verdict, reason, "inclusivity"),
    )


def _channel_rows(result: RunResult, cfg: Config) -> list[SummaryRow]:
    """One row per detection channel (overhaul step 6), when channels differ in anything: its
    own target, detection over every assessed genome of it, and any signal elsewhere."""
    vs = result.variant_summary
    c = vs.coverage if vs else None
    if not channels_shown(c):
        return []
    rows = []
    for r in c.channel_results:  # type: ignore[union-attr]
        level, why = channel_verdict(r, cfg.inclusivity, c.complete)
        judged = r.detected + r.not_detected
        scope = (f"{r.target_genomes:,} genomes of its target (taxon {r.target_taxid}), all "
                 f"years; {r.nontarget_genomes:,} other genomes of the scan")  # fmt: skip
        parts = [
            f"{r.detected_percent:.1f}% detected ({r.detected:,} of {judged:,})"
            if r.detected_percent is not None
            else "no target genome judged"
        ]
        if r.undetermined:
            parts.append(f"{r.undetermined:,} undetermined")
        if r.no_locus:
            parts.append(f"{r.no_locus:,} drafts without the region")
        if r.nontarget_genomes:
            parts.append(f"signal in {r.signal:,} of {r.nontarget_genomes:,} other genomes")
        dye = f" ({r.reporter})" if r.reporter else ""
        rows.append(_row(f"Detection per channel: {r.name}{dye}", scope, ", ".join(parts), level,
                         why, "channels"))  # fmt: skip
    return rows


def _coverage_row(result: RunResult) -> SummaryRow | None:
    vs = result.variant_summary
    c = vs.coverage if vs else None
    if c is None:
        return None
    what = "records" if c.source == "blast_partitioned" else "assemblies"
    scope = f"{c.listed_total:,} {what} listed by NCBI on {c.listed_at[:10]}"
    # one count for the rest (second design review, 2026-12-24: the row pushed the sign-off to
    # a third page); not found, cut, hidden by N and related regions apart: Part B
    parts = [f"{c.assessed_total:,} assessed", f"region found in {c.found:,}"]
    rest = c.assessed_total - c.found
    if rest > 0:
        parts.append(f"{rest:,} without the whole region (Part B)")
    if c.unavailable:
        parts.append(f"{c.unavailable:,} could not be downloaded")
    if c.complete:
        level, reason = Verdict.PASS, ""
    else:
        level = Verdict.INCOMPLETE
        reason = (
            f"{c.listed_total - c.assessed_total - c.unavailable:,} not assessed yet: run again"
        )
    return _fig(
        "coverage",
        _row(
            "Coverage of the target",
            scope,
            ", ".join(parts),
            level,
            reason,
            "variants",
        ),
    )


def summary_rows(result: RunResult, cfg: Config, overview: list[Any]) -> list[SummaryRow]:
    """The rows of the "What was checked" table, in reading order."""
    rows = [_qc_row(result)]
    if result.mode != "qc-only":
        rows += _tier_rows(result, cfg, overview)
        rows.append(_inclusivity_row(result, cfg))
        rows += _channel_rows(result, cfg)
        cov = _coverage_row(result)
        if cov is not None:
            rows.append(cov)
    rows += _unshown_rows(result, rows)
    return rows


# which summary rows (by anchor) show each section's status
_SECTION_ROWS = {
    "oligo_qc": "oligo-qc",
    "specificity": "specificity",
    "amplicon_prediction": "specificity",
    "exclusivity": "specificity",
    "inclusivity": "inclusivity",
}


def _unshown_rows(result: RunResult, rows: list[SummaryRow]) -> list[SummaryRow]:
    """A row for every required section whose status no row shows yet, so the table can never
    read "No flags" while the status line does not (code review, 2026-09-27): e.g. a
    specificity finding that belongs to no search tier (a sequence window that could not be
    fetched, no perfect hit on the intended target) or an organism list that was not searched."""
    out: list[SummaryRow] = []
    required = set(result.overall.required_sections)
    for section in result.sections:
        if section.key not in required:
            continue
        level = section.verdict or Verdict.INCOMPLETE
        anchor = _SECTION_ROWS.get(section.key, "")
        shown = [
            Verdict(r.css)
            for r in rows  # not the rows added here: each section gets its own reason
            if r.anchor == anchor and r.css in Verdict.__members__
        ]
        if _RANK[level] <= _RANK[_worst(shown)]:
            continue
        reason = section.note
        spec = result.specificity
        if section.key in ("specificity", "amplicon_prediction") and spec is not None:
            untiered = [
                f.message
                for f in spec.findings
                if _SEVERITY.get(f.severity) is level and "Tier '" not in f.message
            ]
            reason = untiered[0] if untiered else reason
        title = "Off-target search" if anchor == "specificity" else section.title
        if section.key == "exclusivity":
            title = section.title
        if any(r.check == title and r.result == reason for r in out):
            continue  # sites and products share their untiered finding
        out.append(_row(title, "–", reason, section.verdict, "", anchor))
    return out
