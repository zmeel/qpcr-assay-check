"""Self-contained HTML report (Jinja2, inline SVG chart; no scripts, no external requests)."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from typing import Any

from jinja2 import Environment, PackageLoader, select_autoescape
from markupsafe import Markup, escape

from ..config import Config
from ..oligo.grade import CAVEAT as GRADE_CAVEAT
from ..oligo.grade import site_string
from ..results import CheckResult, RunResult
from ..specificity.assess import LIMITATIONS, NO_SCAN_LIMITATION, SCAN_LIMITATION
from ..specificity.findings import distinct_patterns
from ..specificity.variants import group_off_target_sites
from ..variants.exhaustive import channel_verdict, channels_shown
from ..verdict import STATUS_LABEL
from . import charts as svg
from . import figures
from .grouping import (
    amplicon_order,
    fragment_view,
    gap_text,
    group_products,
    group_sites,
    is_perfect_row,
    plain_tiers,
    share,
    shown_rows,
    site_changes,
    site_frequency,
    spec_overview,
    species_of,
    strains,
    tier_name,
)
from .ncbi_links import linkify, taxon_link
from .summary import summary_rows

GROUP_ROWS_SHOWN = 15  # further rows per grouped table (rows that can fail: always shown)
CLOSEST_VARIANTS_SHOWN = 5  # closest off-target binding variants shown (all in the workbook)

_GROUPS = [
    ("forward", "Forward primer"),
    ("reverse", "Reverse primer"),
    ("probe", "Probe"),
    ("pair", "Primer pair"),
    ("amplicon", "Amplicon"),
]


def _seq_html(seq: str, tail: int = 5) -> Markup:
    """5'-…-3' with the last ``tail`` nt (the 3' end) emphasised."""
    s = str(escape(seq))
    if 0 < tail < len(s):
        s = f'{s[:-tail]}<b class="tail">{s[-tail:]}</b>'
    return Markup(f'<span class="seq">5′-{s}-3′</span>')  # noqa: S704 - content escaped above


def _alignment_html(site: Any, tail: int = 5) -> Markup:
    """Three-line alignment: oligo, match line, subject; mismatches marked, 3' end emphasised.

    Columns belonging to the last ``tail`` oligo bases are underlined; mismatched subject bases
    are highlighted, gaps shaded, and unaligned (not re-aligned) positions shown as dots.
    """
    if getattr(site, "role", None) == "probe":
        tail = 0  # a hydrolysis probe is not extended: no 3' end to emphasise
    q, s, mid = site.q_aln, site.s_aln, site.midline
    n_oligo = sum(c != "-" for c in q)
    seen = 0
    lines: list[list[str]] = [[], [], []]
    for qc, sc, mc in zip(q, s, mid.ljust(len(q)), strict=True):
        is_tail = tail > 0 and qc != "-" and seen >= n_oligo - tail
        if qc != "-":
            seen += 1
        elif tail > 0 and seen >= n_oligo - tail:
            is_tail = True
        if sc == ".":
            klass = "un"
        elif qc == "-" or sc == "-":
            klass = "gp"
        elif mc == " ":
            klass = "mm"
        else:
            klass = ""
        for row, ch, k in ((0, qc, ""), (1, mc, ""), (2, sc, klass)):
            classes = " ".join(c for c in (k, "tail" if is_tail else "") if c)
            ch = str(escape(ch)) if ch != " " else "&nbsp;"
            lines[row].append(f'<span class="{classes}">{ch}</span>' if classes else ch)
    return Markup(  # noqa: S704 - every character was escaped above
        '<pre class="aln">'
        f"5′ {''.join(lines[0])} 3′\n   {''.join(lines[1])}\n   {''.join(lines[2])}"
        "</pre>"
    )


def _compact_html(site: Any, tail: int = 5, suffix: str = "") -> Markup:
    """One-line alignment for narrow tables: the subject in oligo orientation with matching
    bases as dots, mismatches as highlighted letters and gaps as '-'; the 3' end underlined.
    The oligo itself is shown once, in the table header.

    A base that matches only through a degenerate code - the oligo's own (Y against C or T) or an
    ambiguity code in the genome - is written out in grey instead of a dot: it is a match, but it
    is not the same base, and two site variants that differ only there would otherwise be drawn
    identically (user, 2026-10-07)."""
    if getattr(site, "role", None) == "probe":
        tail = 0
    q, s, mid = site.q_aln, site.s_aln, site.midline
    n_oligo = sum(c != "-" for c in q)
    seen = 0
    out: list[str] = []
    for qc, sc, mc in zip(q, s, mid.ljust(len(q)), strict=True):
        is_tail = tail > 0 and (seen >= n_oligo - tail)
        if qc != "-":
            seen += 1
        if sc == ".":
            ch, klass = ".", "un"
        elif qc == "-" or sc == "-":
            ch, klass = sc if sc != "-" else "-", "gp"
        elif mc == " ":
            ch, klass = sc, "mm"
        elif qc != sc:
            ch, klass = sc, "amb"  # a match through a degenerate code: shown, not a dot
        else:
            ch, klass = ".", ""
        classes = " ".join(c for c in (klass, "tail" if is_tail else "") if c)
        ch = str(escape(ch))
        out.append(f'<span class="{classes}">{ch}</span>' if classes else ch)
    if suffix:  # e.g. "(1)": which oligo of the role, as numbered in the column header
        out.append(f' <span class="meta">{escape(suffix)}</span>')
    return Markup(f'<pre class="aln compact">{"".join(out)}</pre>')  # noqa: S704 - escaped


def merge_binding_variants(groups: list[Any]) -> list[Any]:
    """Closest off-target variants of one oligo that bind the same way - the same mismatches
    (position and template base), gaps, unaligned bases and level - are one row: the degenerate
    variants of an oligo, or an unread N, differ only at bases that match (report review
    2026-11-20: 9 of 10 HSV-1 rows were the same HSV-2 primer site). The first, closest, is
    shown; ``merged`` counts the others. Sites are not summed: one site is reported once per
    variant that reaches it."""
    out: list[Any] = []
    index: dict[tuple, int] = {}
    for g in groups:
        pattern = tuple(
            (i, s) for i, (s, m) in enumerate(zip(g.s_aln, g.midline.ljust(len(g.s_aln)),
                                                   strict=False)) if m == " "
        )  # fmt: skip
        key = (re.sub(r"_v\d+$", "", g.query), g.level, g.n_gap, g.n_unaligned,
               g.clean_3prime_nt, pattern)  # fmt: skip
        if key in index:
            first = out[index[key]]
            first.merged += 1
            first.max_sites = max(first.max_sites, g.n_sites)
            continue
        index[key] = len(out)
        out.append(_Merged(g))
    return out


class _Merged:
    """A closest-site row and how many binding-identical variants it stands for."""

    def __init__(self, g: Any) -> None:
        self.g, self.merged, self.max_sites = g, 0, g.n_sites

    def __getattr__(self, name: str) -> Any:
        return getattr(self.g, name)


def floor_matrix(spec: Any) -> list[dict[str, Any]]:
    """The score floors as one row per tier and oligo (degenerate variants as a min-max range):
    the long per-tier sentence of every variant, in a table (report review 2026-11-20, P5)."""
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    for e in spec.score_floors:
        name = re.sub(r"_v\d+$", "", e.query)
        r = rows.setdefault((e.tier, name), {"tier": e.tier, "oligo": name, "length": e.length,
                                             "scores": [], "mm": [], "list_full": False,
                                             "unknown": 0, "sources": set()})  # fmt: skip
        if e.min_score is not None:
            r["scores"].append(e.min_score)
        if e.max_mismatches_reported is not None:
            r["mm"].append(e.max_mismatches_reported)
        r["list_full"] = r["list_full"] or e.list_full
        r["unknown"] += e.searches_without_statistics
        r["sources"].add(e.space_source)

    def span(v: list[int]) -> str:
        return "–" if not v else str(v[0]) if min(v) == max(v) else f"{min(v)}–{max(v)}"

    out = []
    for r in rows.values():
        r["score"] = span(sorted(r["scores"]))
        r["mismatches"] = span(sorted(r["mm"]))
        r["source"] = ("upper bound" if "upper_bound" in r["sources"]
                       else "from hits" if "from_hits" in r["sources"] else "reported")  # fmt: skip
        out.append(r)
    return out


def floor_summary(floors: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The score-floor rows as one sentence for what most rows share (always reported up to,
    list size limit, search space) and the rows that differ (third report review, 2026-11-25:
    nine identical rows in the HSV-1 record). Every row stays in the workbook."""
    if not floors:
        return None

    def key(r: dict[str, Any]) -> tuple[Any, ...]:
        return (r["mismatches"], r["list_full"], r["source"], bool(r["unknown"]))

    common = Counter(map(key, floors)).most_common(1)[0][0]
    same = [r for r in floors if key(r) == common]
    scores = sorted(s for r in same for s in r["scores"])
    score = "–" if not scores else str(scores[0]) if scores[0] == scores[-1] else (
        f"{scores[0]}–{scores[-1]}")  # fmt: skip
    return {
        "n": len(same), "total": len(floors), "mismatches": common[0], "list_full": common[1],
        "source": common[2], "score": score, "exceptions": [r for r in floors if key(r) != common],
    }  # fmt: skip


def floor_per_search(spec: Any) -> dict[str, str]:
    """Per tier of several searches: each search's taxa and floors (F6), as one sentence."""
    from ..specificity.reach import _per_search

    by: dict[str, list[Any]] = {}
    for e in spec.score_floors:
        by.setdefault(e.tier, []).append(e)
    return {t: _per_search(m).strip() for t, m in by.items() if _per_search(m)}


def qc_matrix(result: RunResult) -> dict[str, Any]:
    """The oligo checks as a matrix: one row per check, one column per oligo, the limit once
    (report review 2026-11-20, second round: one row per check and oligo repeated the oligo's
    name under its own heading and squeezed the check column to a word per line). Checks of the
    mix, the pair and the amplicon stay a short list."""
    oligos = amplicon_order(result.oligo_qc.oligos)
    names = [o.name or o.role for o in oligos]
    roles = {o.name or o.role: o.role for o in oligos}
    order: list[str] = []
    cells: dict[str, dict[str, CheckResult]] = {}
    labels: dict[str, str] = {}
    for c in result.oligo_qc.checks:
        if c.subject not in roles:
            continue
        key = c.id.split(".", 1)[1] if "." in c.id else c.id
        if key not in cells:
            order.append(key)
            label = c.name.replace(c.subject, "").strip()
            for word in ("Forward primer", "Reverse primer", "Forward", "Reverse", "Probe"):
                if label.startswith(word):
                    label = label[len(word) :].strip()
                    break
            label = label.lstrip("/ ").strip()
            labels[key] = label[:1].upper() + label[1:]
        cells.setdefault(key, {})[c.subject] = c
    rows = []
    for key in order:
        by = cells[key]
        rules: dict[str, list[str]] = {}
        for name, c in by.items():
            if c.rule:
                rules.setdefault(c.rule, []).append(roles[name])
        if len(rules) <= 1:
            limit = next(iter(rules), "")
        else:
            kinds = {"forward": "primers", "reverse": "primers", "probe": "probe"}
            limit = "; ".join(
                f"{'/'.join(sorted({kinds[r] for r in rs}))}: {rule}" for rule, rs in rules.items()
            )
        rows.append({
            "label": labels[key], "cells": [by.get(n) for n in names], "limit": limit,
            "flagged": [(n, c) for n, c in by.items()
                        if c.status.value in ("WARN", "FAIL") and adds_to_cell(c)],
        })  # fmt: skip
    kinds = {"forward": "Forward", "reverse": "Reverse", "probe": "Probe"}
    others = []
    for key, title in [("mix", "Reaction mix"), *_GROUPS[3:]]:
        items = [c for c in result.oligo_qc.checks if c.subject == key]
        if items:
            others.append((title, items))
    return {
        "columns": [(n, kinds[roles[n]]) for n in names],
        "rows": rows,
        "others": others,
    }


def hits_per_query(spec: Any) -> list[dict[str, Any]]:
    """Per tier and query: BLAST hits, whether the list reached its size limit, whether
    relevant hits may have been cut (the list full and its weakest hit still relevant), the
    relevant alignments, how many were assessed, whether the site cap cut them, and what the
    search could report (report review 2026-11-20, second round: two tables called different
    things "Hit list full")."""
    reached: dict[tuple[str, str], bool] = {}
    cut: dict[tuple[str, str], bool] = {}
    hits: dict[tuple[str, str], int] = {}
    for r in spec.searches:
        for label, n in r["n_hits"].items():
            key = (r["tier"], label)
            hits[key] = hits.get(key, 0) + n
        for s in r["saturation"]:
            key = (r["tier"], s["label"])
            reached[key] = reached.get(key, False) or s["list_full"]
            cut[key] = cut.get(key, False) or s["saturated"]
    counts = {(c.tier, c.query): c for c in spec.counts}
    floors = {(f.tier, f.query): f for f in spec.score_floors}
    out = []
    for key, n in hits.items():
        c, f = counts.get(key), floors.get(key)
        out.append({
            "tier": key[0], "query": key[1], "hits": n,
            "list_reached": reached.get(key, False), "possibly_cut": cut.get(key, False),
            "relevant": c.hsps_relevant if c else None, "assessed": c.sites_assessed if c else None,
            "cut_by_cap": bool(c and c.truncated),
            "score": f.min_score if f else None,
            "mismatches": f.max_mismatches_reported if f else None,
            "space": f.space_source if f else "",
        })  # fmt: skip
    return out


def _flat(d: Any, prefix: str = "") -> dict[str, Any]:
    """A nested mapping as ``{"a.b.c": value}`` (lists kept as values)."""
    if not isinstance(d, dict):
        return {prefix: d}
    out: dict[str, Any] = {}
    for k, v in d.items():
        out.update(_flat(v, f"{prefix}.{k}" if prefix else str(k)))
    return out


#: (group, configuration path) of the limits a reviewer needs to read the record; the oligo
#: limits stand in the oligo QC table (report review 2026-11-20, second round)
LIMITS_SHOWN = [
    ("Reaction", "reaction.annealing_temp_C"), ("Reaction", "reaction.na_mM"),
    ("Reaction", "reaction.mg_mM"), ("Reaction", "reaction.dntp_mM"),
    ("Reaction", "reaction.primer_nM"), ("Reaction", "reaction.probe_nM"),
    ("Inclusivity", "inclusivity.status_axis"), ("Inclusivity", "inclusivity.warn_below_percent"),
    ("Inclusivity", "inclusivity.fail_below_percent"),
    ("Inclusivity", "inclusivity.verdict_window_years"),
    ("Inclusivity", "inclusivity.min_genomes_for_verdict"),
    ("Inclusivity", "inclusivity.min_genomes_per_year"),
    ("Inclusivity", "inclusivity.max_undetermined_percent"),
    ("Variants", "variants.homopolymer_bulges_detectable"), ("Variants", "variants.probe_channels"),
    ("Variants", "variants.judge_from_parts"),
    ("Off-target sites", "specificity.primer_site"), ("Off-target sites", "specificity.probe_site"),
    ("Off-target sites", "specificity.graded_off_target"),
    ("Off-target sites", "specificity.probe_binds_if"),
    ("Off-target sites", "specificity.cautious_tiers"),
    ("Off-target status", "specificity.severity"),
    ("Off-target status", "specificity.off_target_tiers"),
    ("Off-target status", "specificity.tier_waivers"),
    ("Search caps", "specificity.max_sites_per_query"),
    ("Search caps", "specificity.max_amplicon_size"), ("Search caps", "specificity.max_amplicons"),
    ("Search caps", "specificity.partner_scan_max_windows"),
    ("Search caps", "specificity.probe_scan_max_products"),
    ("Report listing (display only; no status depends on it)", "report.needs_attention"),
]  # fmt: skip


def _by_group(
    limits: list[tuple[str, str, str]], differing: Iterable[str] = ()
) -> list[tuple[str, list[tuple[str, str, bool]]]]:
    """The limits one row per group, in their order (third report review: 40 one-value rows);
    each ``(setting, value, differs from the default)`` (Part C review, 2026-11-27: a "≠ default"
    tag ties a limit to the table of settings that differ)."""
    changed = list(differing)
    out: dict[str, list[tuple[str, str, bool]]] = {}
    for group, path, value in limits:
        differs = any(d == path or d.startswith(path + ".") for d in changed)
        out.setdefault(group, []).append((path.split(".", 1)[1], value, differs))
    return list(out.items())


#: the limitation texts Part C shows as its own rows (C3); any other text a record carries
#: (an older version's) is printed as it stands
KNOWN_LIMITATIONS = frozenset([*LIMITATIONS, SCAN_LIMITATION, NO_SCAN_LIMITATION])

#: the BLAST parameters sent with each search (``build_put_params``; result_format with the
#: Get request); the rest of ``parameters.blast.search`` are the tool's own settings
BLAST_SENT = ("program", "database", "word_size", "expect", "filter", "reward", "penalty",
              "gap_open", "gap_extend", "hitlist_size", "result_format")  # fmt: skip


def blast_split(params: dict[str, Any]) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """``(sent with each search, tool settings)`` from the record's BLAST parameters (Part C
    review, 2026-11-27: one row mixed what NCBI received with the tool's own limits). The
    database and BLAST version stand apart in the row."""
    sent: list[tuple[str, str]] = []
    tool: list[tuple[str, str]] = []
    for key, value in params.items():
        if key == "blast_versions":
            continue
        if key == "search" and isinstance(value, dict):
            for k, v in value.items():
                if k != "database":
                    (sent if k in BLAST_SENT else tool).append((k, _plain(v)))
        else:
            tool.append((key, _plain(value)))
    return sent, tool


def limits_applied(config: dict[str, Any]) -> list[tuple[str, str, str]]:
    """``(group, configuration path, value)`` for the limits of :data:`LIMITS_SHOWN` present in the
    record's configuration."""
    out = []
    for group, path in LIMITS_SHOWN:
        node: Any = config
        for part in path.split("."):
            node = node.get(part) if isinstance(node, dict) else None
        if node is not None:
            out.append((group, path, _plain(node)))
    return out


def differing_settings(result: RunResult) -> list[tuple[str, str, str, str]]:
    """``(setting, value, default, source)`` for every setting of the record that differs from
    the packaged defaults of this version, the operational ones (ncbi, report) left out as the
    inputs hash leaves them out; source: the assay file or a configuration file."""
    from ..config import load_config

    defaults = _flat(load_config().model_dump(mode="json"))
    used = _flat(result.config)
    from_assay = set(_flat(result.assay.settings or {}))
    out = []
    for key, value in used.items():
        if key.split(".", 1)[0] in ("ncbi", "report") or defaults.get(key) == value:
            continue
        source = (
            "assay file"
            if any(key == k or key.startswith(k + ".") for k in from_assay)
            else ("configuration file")
        )
        out.append((key, _plain(value), _plain(defaults.get(key, "–")), source))
    return out


_LIMIT = re.compile(r"(?:outside the )?limit [^;]+")
_RESTATES_CELL = re.compile(r"outside the (?:preferred range|limit)")


def adds_to_cell(c: CheckResult) -> bool:
    """Whether a flagged check's message says more than its table cell (value, range of the
    variants, Within / Outside preferred / Outside limit). "GC content of 68.2% is outside the
    preferred range (the worst of 8 variants...)" only restates it; "the 3' end may be too stable
    (mispriming risk)" does not (user, 2026-11-25: condense the report)."""
    return bool(c.message) and not _RESTATES_CELL.search(c.message)


_SEV_RANK = {"FAIL": 0, "INCOMPLETE": 1, "WARN": 2, "INFO": 3}
_PRODUCT_KINDS = ("products_detected", "products_not_detected")


def _worst(findings: list[Any]) -> str | None:
    return min((f.severity for f in findings), key=_SEV_RANK.__getitem__, default=None)


def tier_table(spec: Any, overview: list[Any], site_by_id: dict[str, Any]) -> dict[str, Any]:
    """The specificity findings as one table, a row per searched tier (user, 2026-11-25: eleven
    sentences, each repeated in "All findings", condensed): products detected / amplified,
    primer sites by level, probe sites, the closest primer sites, the evidence missing (short
    wording, the full message as a numbered note) and the tier's status. Each count carries the
    severity of its finding. Findings that fit no column stay a list (``other``). Empty
    (``rows`` = []) for a record whose findings predate the structured fields: the template then
    lists the findings as before."""
    findings = [f for f in spec.findings if "with the E-value cut-off" not in f.message]
    if not any(f.kind for f in findings) and any(
        f.topic in ("sites", "amplicons") for f in findings if f.severity != "INFO"
    ):
        return {"rows": [], "notes": [], "other": []}  # fmt: skip
    gaps: dict[tuple[str, str], list[Any]] = {}
    for f in findings:
        if f.short:
            gaps.setdefault((f.tier, f.short), []).append(f)
    notes: list[str] = []  # numbered in the order the table shows them
    by_tier: dict[str, list[tuple[str, list[Any]]]] = {}
    for (tier, short), fs in gaps.items():
        by_tier.setdefault(tier, []).append((short, fs))

    def gap_cells(tier: str) -> list[dict[str, Any]]:
        out = []
        for short, fs in by_tier.pop(tier, []):
            notes.append(" ".join(f.message for f in fs))
            out.append({"text": gap_text(short, [f.about for f in fs if f.about]),
                        "severity": _worst(fs), "note": len(notes)})  # fmt: skip
        return out

    def cell(fs: list[Any], *kinds: str) -> dict[str, Any]:
        hit = [f for f in fs if f.kind in kinds]
        return {"n": sum(f.count for f in hit), "severity": _worst(hit)}

    closest = figures.closest_by_tier(spec.sites)
    rows = []
    for t in overview:
        fs = [f for f in findings if f.tier == t.tier]
        amps = [a for a in spec.amplicons if a.tier == t.tier]
        products = cell(fs, *_PRODUCT_KINDS)
        rows.append({
            "title": t.title, "tier": t.tier, "n_taxa": t.n_taxa,
            "detected": t.detected, "amplified": t.products,
            "patterns": distinct_patterns(amps, site_by_id) if len(amps) > 1 else 0,
            "products_severity": products["severity"],
            "critical_no_product": cell(fs, "primer_critical_no_product"),
            # "primer_warning": records made on 2026-11-25 before warning sites were split
            "warning": cell(fs, "primer_warning_no_product", "primer_warning"),
            "probe": cell(fs, "probe_critical", "probe_warning"),
            "closest": closest.get(t.tier),  # the same site as Part A's glyph
            "gaps": gap_cells(t.tier),
            "status": _worst([f for f in fs if f.severity != "INFO"]) or "PASS",
            "overview": t,
        })  # fmt: skip
    leftover = [g for tier in list(by_tier) for g in gap_cells(tier)]  # gaps of no listed tier
    other = [f for f in findings
             if not f.kind and not f.short and f.message != spec.scope]  # fmt: skip
    other.sort(key=lambda f: _SEV_RANK[f.severity])
    # a record made before warning sites were split by amplicon counts them all (third report
    # review, 2026-11-25): say so under the table instead of a wrong "without amplicon"
    old_warning = any(f.kind == "primer_warning" for f in findings)
    return {"rows": rows, "notes": notes, "all_tiers": leftover, "other": other,
            "old_warning": old_warning,
            "status_all": _worst([f for f in findings if f.short and not f.tier])}  # fmt: skip


def other_findings(result: RunResult) -> list[str]:
    """Lines of the run's findings (results.json ``overall.rationale``, workbook sheet
    "Findings") that no section of Part B shows: the oligo checks are in the QC matrix and the
    hairpin table, the specificity findings in the tier table, the inclusivity lines in its
    rationale (user, 2026-11-25: "All findings behind the summary" repeated all of them)."""
    qc = result.oligo_qc
    shown = {f"{c.name}: {c.message}" for c in qc.checks if c.message}
    shown |= {
        f"{s.label}: structure with Tm {s.tm_c:.1f} °C at {s.temp_c:g} °C "
        f"({'outside the limit' if s.status.value == 'FAIL' else 'outside the preferred range'})."
        for s in qc.structures
        if s.tm_c is not None
    }
    if result.specificity is not None:
        shown |= {f"Specificity: {f.message}" for f in result.specificity.findings}
    if result.inclusivity is not None:
        shown |= {f"Inclusivity: {line}" for line in result.inclusivity.rationale}
    shown.add("No oligo QC check was outside the preferred range or the limit.")
    return [line for line in result.overall.rationale if line not in shown]


_AMPLICON_LINE = {
    "products_detected": ("likely_detected", "detected by the probe"),
    "products_not_detected": ("amplified_not_detected", "amplified, not detected by the probe"),
}


def _amplicon_line(spec: Any, f: Any) -> str:
    """ "1 amplicon detected by the probe (141 bp on ON845595.1, Influenza B virus)": the sign-off
    line of an amplicon finding (user, 2026-11-27: the full message, with the tier key and the
    mismatch counts, ran to two lines). The full message opens Part B."""
    cls, what = _AMPLICON_LINE[f.kind]
    n = f.count or 0
    mine = [a for a in spec.amplicons if a.tier == f.tier and a.classification == cls]
    # the example from the species with the most of them (second design review, 2026-12-24)
    per_species = Counter(figures.species_name(a.organism or "unknown") for a in mine)
    first = min(
        mine,
        key=lambda a: (-per_species[figures.species_name(a.organism or "unknown")], a.length),
        default=None,
    )
    text = f"{n:,} amplicon{'' if n == 1 else 's'} {what}"
    if first is not None:
        eg = "" if n == 1 else "e.g. "
        text += f" ({eg}{first.length} bp on {first.accession}, {first.organism or 'unknown'})"
    return text


ALN_CHARS_FULL = 72  # forward + probe + reverse bases that fit A4 at 6.5 pt (influenza A: 69)


def alignment_pt(fragments: list[Any]) -> float | None:
    """The print size of the whole-fragment alignments when the three sites are too long for
    A4 at 6.5 pt, else None (S. aureus, 2026-11-30: 26 + 31 + 32 nt made the table wider than
    the page, so the browser printed the whole record about 10% smaller). Never below 5.4 pt."""
    longest = {
        role: max((len(getattr(f, role).s_aln) for f in fragments), default=0)
        for role in ("forward", "probe", "reverse")
    }
    chars = sum(longest.values())
    if chars <= ALN_CHARS_FULL:
        return None
    return max(5.4, round(6.5 * ALN_CHARS_FULL / chars, 1))


OT_SPECIES_SHOWN = 5  # off-target species with an amplicon in Part A; the rest one line


def offtarget_species(product_groups: list[Any], site_groups: list[Any]) -> dict[str, Any]:
    """Part A: one row per off-target species with an amplicon, the probe's detections first,
    with its primer sites (design review, 2026-12-24: the closest primer site named a species
    with no amplicon, while those the probe detects did not stand out). Out-of-scope tiers
    (information only) are left out."""
    sites = {(g.tier, g.species): g for g in site_groups}
    rows = []
    for g in product_groups:
        if g.tier == "out_of_scope":
            continue
        sg = sites.get((g.tier, g.species))
        levels = sg.levels if sg is not None else {}
        rows.append({"species": g.species, "tier": g.tier, "detected": g.n_detected,
                     "amplicons": g.n_products, "records": len(g.records),
                     "critical": levels.get("critical", 0),
                     "warning": levels.get("warning", 0)})  # fmt: skip
    rows.sort(key=lambda x: (-x["detected"], -x["amplicons"], x["species"]))
    rest = rows[OT_SPECIES_SHOWN:]
    more = (
        {"species": len(rest), "amplicons": sum(x["amplicons"] for x in rest),
         "detected": sum(x["detected"] for x in rest)}
        if rest else None
    )  # fmt: skip
    return {"rows": rows[:OT_SPECIES_SHOWN], "more": more}


def _variant_blast(result: RunResult) -> dict[str, int] | None:
    """The variant search's own BLAST, for the Methods (Part C review, 2026-11-27): with
    ``variants.source: blast_partitioned`` records longer than ``direct_scan_max_length`` are
    searched with word size 11, expect 10 and a hit list of at least 500
    (``variants/partitioned.py``)."""
    v = result.config.get("variants", {})
    if v.get("source") != "blast_partitioned" or result.variant_summary is None:
        return None
    return {"direct_max": v.get("direct_scan_max_length", 0),
            "per_search": v.get("blast_records_per_search", 0)}  # fmt: skip


def decision_lines(result: RunResult, summary: list[Any]) -> list[tuple[str, str]]:
    """``(status, text)`` for the sign-off: every finding that exceeds a limit or leaves
    evidence missing in full, then one line per check that needs review (report review
    2026-11-20, second round: 21 lines, 11 of them repeating Part B, pushed the decision box to a
    third page). The full list opens Part B."""
    out: list[tuple[str, str]] = []
    qc = result.oligo_qc
    kinds = {"forward": "Forward primer", "reverse": "Reverse primer", "probe": "Probe"}
    names = {
        o.name or o.role: kinds[o.role] if not o.name or o.name == o.role else o.name
        for o in qc.oligos
    }
    for c in qc.checks:
        if c.status.value == "FAIL":
            # name the oligo: "Tm of 72.5 °C is outside the limit" alone does not say whose;
            # and the limit itself (third report review, 2026-11-25)
            who = names.get(c.subject, c.name) if c.message else c.name
            text = (c.message or f"{c.display} {c.unit}".strip()).rstrip(".")
            limit = _LIMIT.search(c.rule or "")
            out.append(
                ("FAIL", f"{who}: {text}; {limit.group(0) if limit else c.rule}".rstrip("; "))
            )
    for s in qc.structures:
        if s.status.value == "FAIL":
            out.append(("FAIL", f"{s.label}: structure Tm {s.tm_c} °C"))
    spec = result.specificity
    if spec is not None:
        # one line per tier and kind of gap, in the short wording; the full messages open Part B
        # (user, 2026-11-20: the long Incomplete lines pushed the decision box to a third page)
        merged: dict[tuple[str, str, str], list[str]] = {}
        for f in spec.findings:
            if f.severity not in ("FAIL", "INCOMPLETE"):
                continue
            if f.kind in _AMPLICON_LINE and f.tier:  # one short line per tier and kind
                out.append((f.severity, f"Specificity, {tier_name(f.tier)}: "
                            + _amplicon_line(spec, f)))  # fmt: skip
                continue
            key = (f.severity, f.tier, f.short) if f.short else (f.severity, "", f.message)
            about = merged.setdefault(key, [])
            if f.short and f.about:
                about.append(f.about)
        for (severity, tier, text), about in merged.items():
            where = f", {tier_name(tier)}" if tier else ""
            out.append((severity, f"Specificity{where}: {gap_text(text, about)}"))

    for row in summary:
        if row.anchor == "specificity" or row.anchor == "oligo-qc":
            continue  # their findings are listed above
        if row.css in ("FAIL", "INCOMPLETE"):
            out.append((row.css, f"{row.check}: {row.reason or row.result}"))
    for row in summary:
        if row.css == "WARN":
            # one short line each; the evidence is in the row's section of Part B, as the line
            # under the list says (user, 2026-11-25: wrapped lines pushed the box to page 3)
            out.append(("WARN", row.brief or f"{row.check}: {row.reason or row.result}"))
    return out


def _count(value: Any) -> Any:
    """A count with thousands separators (influenza A, 2026-11-27: "73362 judged" beside
    "73,362" elsewhere); anything else as it is."""
    return f"{value:,}" if isinstance(value, int) and not isinstance(value, bool) else value


def _plain(value: Any) -> str:
    """A value as plain text: "key value; key value", lists comma-separated (not Python
    notation: the record is read by people, report review 2026-11-20, second round)."""
    if isinstance(value, dict):
        # an empty mapping reads "none", not a blank (Part C review, 2026-11-27: tier_waivers)
        return "; ".join(f"{k} {_plain(v)}" for k, v in value.items()) or "none"
    if isinstance(value, list | tuple):
        return ", ".join(_plain(v) for v in value) or "none"
    if isinstance(value, bool):
        return "yes" if value else "no"
    return str(value)


def _search_rows(spec: Any) -> list[dict[str, Any]]:
    """Searches grouped by tier for the report table."""
    tiers: dict[str, dict[str, Any]] = {}
    for r in spec.searches:
        t = tiers.setdefault(
            r["tier"],
            {
                "tier": r["tier"], "taxids": [], "rids": [], "hits": {}, "saturated": [], "n": 0,
                "without": [],
                "descriptions": 0, "in_requested": 0, "other": 0, "no_taxid": 0,
            },
        )  # fmt: skip
        res = r.get("restriction")
        if res:
            t["descriptions"] += res["n_descriptions"]
            t["in_requested"] += res["n_taxid_in_requested"]
            t["other"] += res["n_taxid_other"]
            t["no_taxid"] += res["n_without_taxid"]
        t["n"] += 1
        t["taxids"] += [x for x in r["taxids"] if x not in t["taxids"]]
        # the taxa this search left out (" NOT (...)"): the target, a more specific tier's
        # taxa, or the assay's off_target_exclude (rotavirus A, 2026-12-29)
        q = r.get("entrez_query") or ""
        if " NOT " in q:
            gone = [int(x) for x in re.findall(r"txid(\d+)", q.split(" NOT ", 1)[1])]
            t["without"] += [x for x in gone if x not in t["without"]]
        if r.get("rid"):
            t["rids"].append((r["rid"], (r.get("submitted_at") or "")[:10]))
        for label, n in r["n_hits"].items():
            t["hits"][label] = t["hits"].get(label, 0) + n
        t["saturated"] += [s["label"] for s in r["saturation"] if s["saturated"]]
    return list(tiers.values())


def _tm(value: float | None) -> str:
    if value is None:
        return "none"
    return "< 0" if value < 0 else f"{value:.1f}"


def _dg(value: float | None) -> str:
    return "" if value is None else f"{value:+.2f}"


def _environment() -> Environment:
    env = Environment(
        loader=PackageLoader("qpcr_assay_check.report", "templates"),
        autoescape=select_autoescape(["html", "j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["seq_html"] = _seq_html
    env.filters["aln_html"] = _alignment_html
    env.filters["aln_compact"] = _compact_html
    env.filters["changes"] = site_changes
    env.filters["tm"] = _tm
    env.filters["dg"] = _dg
    env.filters["ncbi"] = linkify
    env.filters["taxon"] = taxon_link
    env.filters["plain"] = _plain
    env.tests["adding"] = adds_to_cell
    env.filters["tier_name"] = tier_name
    env.filters["share"] = share
    env.filters["n"] = _count
    env.filters["strains"] = strains
    env.filters["plain_tiers"] = plain_tiers
    return env


def _channel_table(result: RunResult, cfg: Config) -> list[tuple[Any, Any, str]]:
    """``(channel result, status, reason)`` rows when the channels differ in anything."""
    c = result.variant_summary.coverage if result.variant_summary else None
    if not channels_shown(c):
        return []
    return [(r, *channel_verdict(r, cfg.inclusivity, c.complete))  # type: ignore[union-attr]
            for r in c.channel_results]  # type: ignore[union-attr]  # fmt: skip


def render_report(result: RunResult, cfg: Config) -> str:
    """Render the evaluation record as one self-contained HTML document."""
    spec = result.specificity
    shown: list[Any] = []
    hidden = hidden_sites = 0
    if spec is not None:
        grouped = merge_binding_variants(group_off_target_sites(spec.sites))
        limit = CLOSEST_VARIANTS_SHOWN
        shown, hidden = grouped[:limit], max(0, len(grouped) - limit)
        hidden_sites = sum(g.max_sites for g in grouped[limit:])
    species = species_of(result.taxonomy_breakdown)
    site_by_id = {s.id: s for s in spec.sites} if spec else {}
    product_groups = group_products(spec.amplicons, site_by_id, species) if spec else []
    site_groups = group_sites(spec.sites, species) if spec else []
    vs = result.variant_summary
    fragments = (
        fragment_view(
            vs.fragments,
            vs.fragment_total,
            cfg.variants.homopolymer_bulges_detectable,
            rule=cfg.report.needs_attention,
            oligos=vs.oligos,
        )  # fmt: skip
        if vs and vs.fragments
        else None
    )
    rows_of_searches = _search_rows(spec) if spec is not None else []
    evidence_rows = [
        (e, sum(r.count for o in (vs.oligos if vs else []) for r in o.rows
                if r.oligo_name == e.oligo and site_string(r.q_aln, r.s_aln) == e.variant))
        for e in result.assay.evidence
    ]  # fmt: skip
    # per oligo: its records, how many bind perfectly, and the others per class (Part A line)
    oligo_totals: list[tuple[dict[str, int], Any, dict[str, int]]] = []
    for o in amplicon_order(vs.oligos if vs else []):
        counts: dict[str, int] = {}
        for row in o.rows:
            if row.grade and row.grade != "perfect":
                counts[row.grade] = counts.get(row.grade, 0) + row.count
        perfect = sum(r.count for r in o.rows if is_perfect_row(r))
        oligo_totals.append(({"total": o.total_measured, "n_perfect": perfect}, o, counts))
    figs: dict[str, Any] = {}
    if cfg.report.include_charts:
        figs = {
            "tm": figures.tm_strip(result, cfg),
            "window": figures.window_meter(result, cfg),
            "coverage": figures.coverage_steps(result, cfg),
            "species": figures.species_bars(result, cfg),
            **{f"tier:{t}": g for t, g in figures.site_glyphs(result, cfg).items()},
        }
    overview = spec_overview(spec, result.assay, rows_of_searches) if spec else []
    summary = summary_rows(result, cfg, overview)
    floors = floor_matrix(spec) if spec else []
    template = _environment().get_template("report.html.j2")
    return template.render(
        figures=figs,
        chart_defs=Markup(svg.defs()) if figs else "",  # noqa: S704 - constant SVG
        site_maps=figures.site_maps(result) if cfg.report.include_charts else [],
        year_panels=figures.year_panels(result, cfg) if cfg.report.include_charts else None,
        level_map=figures.site_level_map(result, cfg) if cfg.report.include_charts else None,
        structure_strip=figures.structure_strip(result, cfg) if cfg.report.include_charts else None,
        coverage_figure=figures.coverage_accounting(result) if cfg.report.include_charts else None,
        oligo_totals=oligo_totals,
        qc_rows=qc_matrix(result),
        decisions=decision_lines(result, summary),
        limits_by_group=_by_group(
            limits_applied(result.config), (d[0] for d in differing_settings(result))
        ),
        differing=differing_settings(result),
        blast_sent=blast_split(spec.parameters.get("blast") or {})[0] if spec else [],
        blast_tool=blast_split(spec.parameters.get("blast") or {})[1] if spec else [],
        variant_blast=_variant_blast(result),
        offtarget_species=offtarget_species(product_groups, site_groups),
        aln_pt=alignment_pt(vs.fragments) if vs and vs.fragments else None,
        scan_off=bool(spec) and NO_SCAN_LIMITATION in spec.limitations,
        no_scan_limitation=NO_SCAN_LIMITATION,
        other_limitations=[
            t for t in (spec.limitations if spec else []) if t not in KNOWN_LIMITATIONS
        ],
        incomplete_queries=[
            q
            for q in (hits_per_query(spec) if spec else [])
            if q["possibly_cut"] or q["cut_by_cap"]
        ],
        site_by_id=site_by_id,
        floor_sum=floor_summary(floors) if spec else None,
        floor_searches=floor_per_search(spec) if spec else {},
        r=result,
        product_groups=product_groups,
        fragments=fragments,
        site_groups=site_groups,
        products_shown=shown_rows(product_groups, "n_detected", GROUP_ROWS_SHOWN),
        sites_shown=shown_rows(site_groups, "n_critical", GROUP_ROWS_SHOWN),
        grade_caveat=GRADE_CAVEAT,
        site_pct=site_frequency(vs.oligos) if vs else {},
        evidence_rows=evidence_rows,
        qc=result.oligo_qc,
        assay=result.assay,
        spec=spec,
        shown_variants=shown,
        hidden_variants=hidden,
        hidden_variant_sites=hidden_sites,
        search_rows=rows_of_searches,
        spec_overview=overview,
        tiers=tier_table(spec, overview, site_by_id) if spec else None,
        other_findings=other_findings(result),
        pending=[s for s in result.sections if s.state != "evaluated"],
        status_label=STATUS_LABEL[result.overall.verdict],
        channel_table=_channel_table(result, cfg),
        summary=summary,
    )
