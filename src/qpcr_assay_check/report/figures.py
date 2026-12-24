"""From a run's results to the report's figures (report review 2026-11-20): the inputs of
:mod:`.charts`, built here so the chart functions take plain numbers and can be tested alone."""

from __future__ import annotations

import re
from typing import Any

from markupsafe import Markup

from ..config import Config
from ..inclusivity.models import fragment_window, status_last_year, status_years
from ..results import RunResult
from ..specificity.closest import closest_key, drawable_primer_site
from . import charts
from .grouping import amplicon_order

#: genomes without a detectable copy: a class-neutral grey, not the "at risk" pattern, as they
#: may be at risk or likely failure (design review, 2026-12-24)
NO_COPY = "#7A8794"


def _markup(svg: str) -> Markup | None:
    return Markup(svg) if svg else None  # noqa: S704 - SVG from numbers, names escaped


def _counts(y: Any) -> charts.Counts:
    return charts.Counts(
        detectable=y.detectable, at_risk=y.at_risk, likely_failure=y.likely_failure,
        deleted=getattr(y, "possible_deletion", 0), undetermined=y.undetermined,
    )  # fmt: skip


def tm_strip(result: RunResult, cfg: Config) -> Markup | None:
    """Tm per oligo against the primer bands (P1, oligo design row)."""
    status = {c.id: c.status.value for c in result.oligo_qc.checks}
    rows = [
        charts.TmRow(
            name=o.name or o.role,
            tm_min=o.tm_c_min,
            tm_max=o.tm_c_max,
            status=status.get(f"{o.name or o.role}.tm", "PASS"),
            primer=o.role != "probe",
        )  # fmt: skip
        for o in amplicon_order(result.oligo_qc.oligos)
    ]
    t = cfg.thresholds.primer.tm_c
    return _markup(
        charts.tm_strip(
            rows, tuple(t.pass_range), tuple(t.fail_range), cfg.reaction.annealing_temp_C
        )
    )


def window(result: RunResult, cfg: Config) -> Any:
    """The pooled status window of the whole fragment (None without one)."""
    inc = result.inclusivity
    if inc is None or not inc.exhaustive:
        return None
    return fragment_window(
        status_years(inc), cfg.inclusivity.verdict_window_years, status_last_year(inc)
    )


def window_meter(result: RunResult, cfg: Config) -> Markup | None:
    """The status window against the limits (P1, target detection row)."""
    w = window(result, cfg)
    if w is None:
        return None
    return _markup(
        charts.window_meter(
            _counts(w), cfg.inclusivity.warn_below_percent, cfg.inclusivity.fail_below_percent
        )
    )


def coverage_steps(result: RunResult, cfg: Config) -> Markup | None:
    """Listed, assessed, region found, judged in the status window (P1, coverage row)."""
    vs = result.variant_summary
    c = vs.coverage if vs else None
    if c is None:
        return None
    steps = [("listed", c.listed_total), ("assessed", c.assessed_total),
             ("region found", c.found)]  # fmt: skip
    w = window(result, cfg)
    inc = result.inclusivity
    axis = "collected" if inc is not None and inc.status_axis == "collection" else "released"
    span = (f"{axis} {w.first}–{w.last}", w.n) if w is not None else None
    return _markup(charts.coverage_steps(steps, span))


def _year_rows(result: RunResult, cfg: Config, axis: str) -> list[charts.YearRow]:
    """The bars of one year figure: per release year, or per collection year with first, in time
    order, the records without a usable date and those collected before the window (not years,
    so not drawn pale). The status axis carries the window bracket. One builder for Part A and
    Part B (code review 2026-11-26: two copies had drifted)."""
    inc = result.inclusivity
    w = window(result, cfg)
    if inc is None or w is None:
        return []
    few_below = cfg.inclusivity.min_genomes_per_year
    status = (inc.status_axis == "collection") == (axis == "collection")
    ca = inc.collection
    years = inc.fragment_years if axis == "release" else (ca.years if ca is not None else [])
    rows = [
        charts.YearRow(label=str(y.year), counts=_counts(y),
                       in_window=status and w.first <= y.year <= w.last,
                       few=_counts(y).judged < few_below)
        for y in years
    ]  # fmt: skip
    if axis == "collection" and ca is not None:
        extra = [
            charts.YearRow(label=name, counts=_counts(y))
            for y, name in ((ca.not_read, "date not read"), (ca.undated, "no usable date"),
                            (ca.earlier, f"before {ca.first_year}"))
            if y.with_region or y.possible_deletion
        ]  # fmt: skip
        rows = [*extra, *rows]
    return rows


def _sum_counts(rows: list[charts.YearRow]) -> charts.Counts:
    return charts.Counts(**{
        k: sum(getattr(r.counts, k) for r in rows)
        for k in ("detectable", "at_risk", "likely_failure", "deleted", "undetermined")
    })  # fmt: skip


def year_bars(result: RunResult, cfg: Config) -> Markup | None:
    """Part A: the outcome per year on the status axis, the window bracketed (P2). Compact: the
    years before the window are one bar (design review, 2026-12-24: twelve near-identical bars
    in Part A; every year stays in Part B's figures)."""
    inc = result.inclusivity
    w = window(result, cfg)
    if inc is None or w is None:
        return None
    axis = "collection" if inc.status_axis == "collection" else "release"
    rows = _year_rows(result, cfg, axis)
    undated = [r for r in rows if not r.label.isdigit() and not r.label.startswith("before ")]
    earlier = [r for r in rows if r.label.startswith("before ")
               or (r.label.isdigit() and int(r.label) < w.first)]  # fmt: skip
    in_window = [r for r in rows if r.label.isdigit() and int(r.label) >= w.first]
    if earlier:
        undated.append(charts.YearRow(label=f"before {w.first}", counts=_sum_counts(earlier)))
    return _markup(charts.year_bars([*undated, *in_window], title=f"Outcome per {axis} year"))


_BINOMIAL = re.compile(r"^(?:Candidatus\s+)?([A-Z][a-z]+)\s+(sp\.|[a-z][a-z-]+)")


def species_name(name: str) -> str:
    """The species of an organism name: genus and epithet ("Campylobacter fetus subsp.
    venerealis" -> "Campylobacter fetus", "Campylobacter sp. P0109" -> "Campylobacter sp."); a
    name that is no binomial (a virus) without its strain in brackets."""
    base = re.sub(r"\s*\(.*\)\s*$", "", name).strip()
    base = re.sub(r"^(?:uncultured|unclassified)\s+", "", base)  # an unnamed species too
    m = _BINOMIAL.match(base)
    return f"{m.group(1)} {m.group(2)}" if m else base


def species_counts(result: RunResult, bulges: bool) -> list[tuple[str, charts.Counts]]:
    """Every genome with the whole region, per species, by the outcome of its combination (all
    years). Drafts possibly unassembled and genomes detectable only from parts (not counted)
    are undetermined, shared over a combination's organisms by their counts, as in the
    whole-fragment table."""
    from .grouping import fragment_outcome

    vs = result.variant_summary
    if vs is None or not vs.fragments:
        return []
    out: dict[str, dict[str, int]] = {}
    for f in vs.fragments:
        outcome = fragment_outcome(f, bulges)[0] or "not classified"
        key = {"detectable": "detectable", "at risk": "at_risk",
               "likely failure": "likely_failure"}.get(outcome, "undetermined")  # fmt: skip
        moved = getattr(f, "unassembled", 0) if key != "detectable" else 0
        if not getattr(f, "from_parts_counted", True):
            moved += getattr(f, "from_parts", 0)
        orgs = [(n, c) for n, c in (f.organisms or [("unknown", f.count)])]
        total = sum(c for _n, c in orgs) or 1
        left = moved
        for i, (name, c) in enumerate(sorted(orgs, key=lambda x: -x[1])):
            share = left if i == len(orgs) - 1 else min(left, round(moved * c / total))
            left -= share
            row = out.setdefault(species_name(name), {})
            row[key] = row.get(key, 0) + c - share
            row["undetermined"] = row.get("undetermined", 0) + share
    rows = [(sp, charts.Counts(**v)) for sp, v in out.items()]
    return sorted(rows, key=lambda x: (-x[1].total, x[0]))


SPECIES_SHOWN = 5  # the largest species always; others with missed genomes too, up to 10 rows


def species_bars(result: RunResult, cfg: Config) -> Markup | None:
    """Part A: detection per species (design review, 2026-12-24: "99.2% detectable" hid that
    C. fetus and C. concisus are missed). Only when the genomes fall into two species or more;
    the largest species, every species with 10 or more genomes not detected, the rest one bar."""
    rows = species_counts(result, cfg.variants.homopolymer_bulges_detectable)
    if len(rows) < 2:
        return None
    missed = [r for r in rows[SPECIES_SHOWN:] if r[1].at_risk + r[1].likely_failure >= 10]
    shown = [*rows[:SPECIES_SHOWN], *missed][:10]
    rest = [r for r in rows if r not in shown]
    genera = {sp.split()[0] for sp, _c in shown}

    def label(sp: str) -> str:
        parts = sp.split()
        if parts[1:] == ["sp."]:  # second design review, 2026-12-24: "C. sp." was unclear
            return "species not named" if len(genera) == 1 else f"{parts[0]}, species not named"
        if len(genera) == 1 and len(parts) > 1:
            return f"{parts[0][0]}. {' '.join(parts[1:])}"
        return sp

    bars = [charts.YearRow(label=label(sp), counts=c) for sp, c in shown]
    if rest:
        others = _sum_counts([charts.YearRow("", c) for _s, c in rest])
        bars.append(charts.YearRow(label=f"{len(rest)} other species", counts=others))
    title = f"Genus {next(iter(genera))}" if len(genera) == 1 else "Outcome per species"
    return _markup(charts.year_bars(bars, title=title))


PANEL_W = 600  # two fit side by side on screen (user, 2026-11-26); stacked in print


def year_panels(result: RunResult, cfg: Config) -> dict[str, Any] | None:
    """Part B's two year figures, side by side on screen (user, 2026-11-26): by release year and
    by collection year, the status axis bracketed. The numbers: workbook, sheet "Inclusivity"."""
    inc = result.inclusivity
    w = window(result, cfg)
    if inc is None or w is None or not inc.fragment_years:
        return None
    release = charts.year_bars(_year_rows(result, cfg, "release"), width=PANEL_W,
                               title="By release year")  # fmt: skip
    rows = _year_rows(result, cfg, "collection") if inc.collection is not None else []
    collection = charts.year_bars(rows, width=PANEL_W, title="By collection year") if rows else ""
    return {
        "release": Markup(release),  # noqa: S704 - SVG from numbers, labels escaped
        "collection": Markup(collection) if collection else None,  # noqa: S704
        "status": "collection" if inc.status_axis == "collection" else "release",
        "window": w,
    }


def mismatch_columns(result: RunResult) -> list[tuple[str, str, str, int, dict[int, Any]]]:
    """Per oligo of the assay: ``(name, role, sequence, judged genomes, {base index: column})``,
    from the per-oligo variant rows (every judged genome's best copy). A mismatch counts at its
    oligo base with the class of the whole site; a base matching through a degenerate code is not
    a mismatch; a gap counts at the base it lies at (an inserted template base: the base before)."""
    vs = result.variant_summary
    if vs is None:
        return []
    by_name: dict[str, list[Any]] = {}
    roles: dict[str, str] = {}
    for o in vs.oligos:
        for row in o.rows:
            name = row.oligo_name or o.oligo
            by_name.setdefault(name, []).append(row)
            roles[name] = o.role
    out = []
    for oligo in result.assay.amplicon_list:
        rows = by_name.get(oligo.name)
        if not rows:
            continue
        columns: dict[int, charts.SiteColumn] = {}
        judged = 0
        for row in rows:
            judged += row.count
            pos = 0
            for q, s, m in zip(row.q_aln, row.s_aln, row.midline.ljust(len(row.q_aln)),
                               strict=False):  # fmt: skip
                if q == "-":
                    columns.setdefault(max(0, pos - 1), charts.SiteColumn()).gaps += row.count
                    continue
                if s == "-":
                    columns.setdefault(pos, charts.SiteColumn()).gaps += row.count
                elif m == " " and s != ".":
                    col = columns.setdefault(pos, charts.SiteColumn())
                    cls = row.grade or "indeterminate"
                    cls = "tolerated" if cls == "perfect" else cls
                    col.by_class[cls] = col.by_class.get(cls, 0) + row.count
                pos += 1
        out.append((oligo.name, roles[oligo.name], oligo.sequence, judged, columns))
    return out


def site_maps(result: RunResult) -> list[Markup]:
    """Per oligo, where the target genomes differ from it (P3)."""
    maps = mismatch_columns(result)
    # one scale for all maps of the record, topped at the largest share, so that a few genomes
    # show and the oligos stay comparable (user, 2026-12-12)
    largest = max((c.total / judged for _n, _r, _s, judged, cols in maps if judged
                   for c in cols.values() if c.total), default=1.0)  # fmt: skip
    top = charts.scale_top(largest)
    out = []
    for name, role, seq, judged, columns in maps:
        svg = charts.site_map(name, seq, judged, columns, 0 if role == "probe" else 5,
                              top_share=top)  # fmt: skip
        if svg:
            out.append(Markup(svg))  # noqa: S704 - SVG from numbers, names escaped
    return out


def mismatch_rows(result: RunResult) -> list[list[object]]:
    """The site maps' numbers for the workbook: one row per oligo base with a mismatch or gap."""
    rows: list[list[object]] = []
    for name, _role, seq, judged, columns in mismatch_columns(result):
        for i in sorted(columns):
            c = columns[i]
            rows.append([name, i + 1, -(len(seq) - i), seq[i], judged, c.total,
                         c.by_class.get("tolerated", 0), c.by_class.get("at_risk", 0),
                         c.by_class.get("likely_failure", 0), c.by_class.get("indeterminate", 0),
                         c.gaps])  # fmt: skip
    return rows


def closest_by_tier(sites: list[Any]) -> dict[str, Any]:
    """Per tier, the closest primer site that can prime (warning or critical level), by the one
    rule of :func:`..specificity.closest.closest_key`: the tier table, Part A's dot, the
    off-target map and the per-species table all name the same site."""
    best: dict[str, Any] = {}
    for s in sites:
        if not drawable_primer_site(s) or s.level not in ("warning", "critical"):
            continue
        if s.tier not in best or closest_key(s) < closest_key(best[s.tier]):
            best[s.tier] = s
    return best


def _zones(cfg: Config) -> charts.Zones:
    c, w = cfg.specificity.primer_site.critical, cfg.specificity.primer_site.warning
    return charts.Zones(crit_mm=c.max_mismatches, crit_gaps=c.max_gaps,
                        crit_clean=c.min_clean_3prime_nt, warn_mm=w.max_mismatches,
                        warn_gaps=w.max_gaps, warn_clean=w.min_clean_3prime_nt)  # fmt: skip


def _primer_length(result: RunResult) -> int:
    return max((len(o.sequence) for o in result.assay.oligo_list if o.role != "probe"),
               default=24)  # fmt: skip


def _point(s: Any, label: str) -> charts.MapPoint:
    return charts.MapPoint(
        label=label, tier=s.tier, mismatches=s.n_mismatch, clean3=s.clean_3prime_nt,
        gaps=s.n_gap, level=s.level,
        title=(f"{label}: closest primer site {s.query} on {s.accession}, {s.n_mismatch} "
               f"mismatch(es), {s.n_gap} gap(s), {s.clean_3prime_nt} clean 3′ nt, {s.level}"),
    )  # fmt: skip


MAP_POINTS = 40  # marks in the off-target site map; the rest in the workbook


def site_level_map(result: RunResult, cfg: Config) -> dict[str, Any] | None:
    """Each off-target organism's closest primer site against the site levels (third report
    review, 2026-11-25, M1): one mark per tier and species, every level included, the probe sites
    as a line of text (no 3' rule applies to them)."""
    from .grouping import species_of, tier_name

    spec = result.specificity
    if spec is None:
        return None
    species = species_of(result.taxonomy_breakdown)
    best: dict[tuple[str, str], Any] = {}
    probes: dict[tuple[str, str], Any] = {}
    for s in spec.sites:
        if s.source == "blast_partial_worst_case" or not s.q_aln:
            continue
        name = (species.get(s.taxid) if s.taxid else None) or s.organism or "unknown organism"
        into = probes if s.role == "probe" else best
        if s.role == "probe" and s.level == "minor":
            continue
        old = into.get((s.tier, name))
        if old is None or closest_key(s) < closest_key(old):
            into[(s.tier, name)] = s
    if not best and not probes:
        return None
    ranked = sorted(best.items(), key=lambda kv: (closest_key(kv[1]), kv[0]))
    shown = ranked[:MAP_POINTS]
    points = [_point(s, name) for (_tier, name), s in shown]
    for n, pt in enumerate(points, 1):
        pt.number = n
    key = [
        {"n": n, "organism": name, "tier": s.tier, "query": s.query, "accession": s.accession,
         "mismatches": s.n_mismatch, "gaps": s.n_gap, "clean3": s.clean_3prime_nt,
         "level": s.level}
        for n, ((_tier, name), s) in enumerate(shown, 1)
    ]  # fmt: skip
    svg = charts.site_level_map(points, _zones(cfg), _primer_length(result)) if points else ""
    probe_line = "; ".join(
        f"{name} ({tier_name(s.tier)}): {s.query}, {s.n_mismatch} mm"
        + (f", {s.n_gap} gap(s)" if s.n_gap else "") + f", {s.level}"
        for (_tier, name), s in sorted(probes.items(), key=lambda kv: (kv[1].n_mismatch, kv[0]))
    )  # fmt: skip
    return {
        "svg": Markup(svg) if svg else None,  # noqa: S704 - SVG from numbers, names escaped
        "n": len(points), "more": len(ranked) - len(shown), "probes": probe_line, "key": key,
    }  # fmt: skip


def site_glyphs(result: RunResult, cfg: Config | None = None) -> dict[str, Markup]:
    """Per tier, the closest primer site as a dot on the site-level zones (third report review,
    2026-11-25, M1b: in the cell glyph a perfect match was the emptiest picture)."""
    from ..config import load_config

    spec = result.specificity
    if spec is None:
        return {}
    cfg = cfg or load_config()
    out = {}
    for tier, s in closest_by_tier(spec.sites).items():
        p = _point(s, s.organism or "unknown organism")
        p.title = (f"closest {s.role} site: {s.n_mismatch} mismatch(es), {s.n_gap} gap(s), "
                   f"{s.clean_3prime_nt} clean 3′ nt, {s.level}, "
                   f"{s.organism or 'unknown'}")  # fmt: skip
        svg = charts.site_dot(p, _zones(cfg), _primer_length(result))
        if svg:
            out[tier] = Markup(svg)  # noqa: S704 - SVG from numbers, label escaped
    return out


_STRUCT_GROUP = {"hairpin": "hairpin", "homodimer": "self-dimer", "heterodimer": "dimer",
                 "end_dimer": "3′ end"}  # fmt: skip


def structure_strip(result: RunResult, cfg: Config) -> Markup | None:
    """Every hairpin and dimer against the review and limit temperatures (third report review,
    2026-11-25, M5); the flagged ones keep their sequence drawing in the table below it."""
    qc = result.oligo_qc
    if not qc.structures:
        return None
    t = cfg.thresholds.structures
    fail = t.fail_tm_c if t.fail_tm_c is not None else cfg.reaction.annealing_temp_C
    rows = [
        charts.StructRow(group=_STRUCT_GROUP.get(s.kind, s.kind),
                         label=" / ".join(s.subjects) if s.kind != "end_dimer"
                         else " on ".join(s.subjects),
                         tm=s.tm_c, status=s.status.value, found=s.found)
        for s in sorted(qc.structures, key=lambda s: list(_STRUCT_GROUP).index(s.kind)
                        if s.kind in _STRUCT_GROUP else 9)
    ]  # fmt: skip
    return _markup(charts.structure_strip(rows, t.warn_tm_c, fail))


def coverage_accounting(result: RunResult) -> Markup | None:
    """Where every listed record went, and per oligo and for the whole fragment how many genomes
    have a detectable copy (third report review, 2026-11-25, M6). A genome can lack a detectable
    copy for more than one oligo, so the per-oligo shortfalls need not add up to the escapes."""
    vs = result.variant_summary
    c = vs.coverage if vs else None
    if c is None or not c.listed_total:
        return None
    what = "records" if c.source == "blast_partitioned" else "assemblies"
    seen = c.found + c.contig_break + c.masked + c.related_only + c.not_found
    other = max(0, c.assessed_total - seen)
    waiting = max(0, c.listed_total - c.assessed_total)
    listed = charts.AcctBar(
        f"{c.listed_total:,} {what} listed",
        [("#5B7C99", c.found, "region found"), ("url(#q-und)", c.contig_break, "cut by an end"),
         ("url(#q-und)", c.masked, "hidden by N"), ("#B7C4CF", c.related_only, "related only"),
         ("url(#q-del)", c.not_found, "not found"), ("url(#q-und)", other, "other"),
         ("#FFFFFF", waiting, "not assessed yet")],
        "; ".join(f"{n:,} {name}" for n, name in (
            (c.found, "region found"), (c.not_found, "not found"),
            (c.related_only, "related only"), (c.contig_break, "cut by an end"),
            (c.masked, "hidden by N"), (other, "other"), (waiting, "not assessed yet"),
        ) if n),
    )  # fmt: skip
    bars = [listed]
    cc = c.copies
    if cc is not None and cc.genomes:
        roles = [r for r in ("forward", "probe", "reverse")
                 if any(o.role == r for o in cc.oligos)]  # fmt: skip
        first = True
        for role in roles:
            none = cc.role_none.get(role, 0)
            und = cc.role_undetermined.get(role, 0)
            names = [o.name for o in cc.oligos if o.role == role]
            label = f"{role} {names[0]}" if len(names) == 1 and names[0] != role else role
            bars.append(charts.AcctBar(
                label, [("#2F6FA8", cc.genomes - none - und, "detectable copy"),
                        ("url(#q-und)", und, "undetermined"),
                        (NO_COPY, none, "no detectable copy")],
                f"{cc.genomes - none - und:,} · {none:,} without" + (f" · {und:,} undetermined"
                                                                     if und else ""),
                gap_before=first,
            ))  # fmt: skip
            first = False
        und = cc.undetermined
        bars.append(charts.AcctBar(
            "whole fragment", [("#2F6FA8", cc.with_detectable_copy, "detectable copy"),
                               ("url(#q-und)", und, "undetermined"),
                               (NO_COPY, cc.escapes, "escapes")],
            f"{cc.with_detectable_copy:,} · {cc.escapes:,} escapes"
            + (f" · {und:,} undetermined" if und else ""),
        ))  # fmt: skip
    return _markup(charts.accounting(bars))
