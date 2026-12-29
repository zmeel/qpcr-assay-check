"""Excel workbook output (openpyxl)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from ..config import Config
from ..results import RunResult
from ..specificity.variants import group_off_target_sites
from ..variants.exhaustive import channel_verdict, channels_shown
from ..verdict import STATUS_LABEL
from .figures import species_are_named, species_counts
from .grouping import (
    amplicon_order,
    fragment_outcome,
    fragment_view,
    site_changes,
    spec_overview,
)
from .ncbi_links import accession_url, taxon_url

_FILL = {
    "PASS": "D7EFE3",
    "WARN": "FBE7C0",
    "FAIL": "F4CFCF",
    "INFO": "E6EAEE",
    "INCOMPLETE": "D9DFE8",
    # review status labels (report summary, 2026-09-27); "No flags" neutral, as in the report
    "No flags": "E6EAEE",
    "Review": "FBE7C0",
    "Exceeds limit": "F4CFCF",
    "Incomplete": "D9DFE8",
    "Not assessed": "D9DFE8",
}


def _r1(x: float | None) -> float | None:
    """One decimal, or empty."""
    return None if x is None else round(x, 1)


def _sheet(
    wb: Workbook, title: str, header: list[str], rows: list[list[object]], status_col: int | None
) -> None:
    ws = wb.create_sheet(title)
    ws.append(header)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for row in rows:
        ws.append(row)
    if status_col is not None:
        for r in ws.iter_rows(min_row=2):
            cell = r[status_col]
            colour = _FILL.get(str(cell.value))
            if colour:
                cell.fill = PatternFill("solid", fgColor=colour)
    for i, col in enumerate(ws.columns, start=1):
        width = min(80, max(len(str(c.value)) if c.value is not None else 0 for c in col) + 2)
        ws.column_dimensions[get_column_letter(i)].width = max(10, width)
    taxid_cols = {i for i, h in enumerate(header) if h in ("Taxonomy ID", "Taxid")}
    for r in ws.iter_rows(min_row=2):
        for i, cell in enumerate(r):
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if cell.value is None or cell.value == "":
                continue
            url = taxon_url(cell.value) if i in taxid_cols else None
            if url is None and isinstance(cell.value, str):
                url = accession_url(cell.value)  # a cell holding exactly one accession
            if url:
                cell.hyperlink = url
                cell.font = Font(color="0563C1", underline="single")
    ws.freeze_panes = "A2"


def _run_length_rows(rl: Any) -> list[list[object]]:
    """Homopolymer length variants and how far to trust them (advisor subagent, 2026-09-26)."""
    if rl is None:
        return []
    return [
        ["Run-length variant in a copy", "", rl.genomes, "", ""],
        ["  ...on the copy judged", "", rl.on_best_copy, "", ""],
        ["  ...copies disagree", "", rl.mixed, "", ""],
        ["  ...detection depends on the bulge setting", "", rl.decided_by_rule, "", ""],
        *[[f"  ...assembly level {level}", "variant / assessed", n, tot, ""]
          for level, (n, tot) in rl.by_level.items()],
        *[["  ...variant", v, n, "", ""] for v, n in rl.variants],
    ]  # fmt: skip


def _section_status(result: RunResult, section: Any) -> str:
    """A section's status as the report names it."""
    return STATUS_LABEL[section.verdict] if section.verdict else "Not assessed"


def _fragment_listing(vs: Any, bulges: bool, cfg: Config | None) -> dict[int, str]:
    """Per combination (by ``id``): whether the report gives it a row of its own and why, by the
    rule of ``report.needs_attention`` (user and advisor, 2026-11-27)."""
    view = fragment_view(
        vs.fragments, vs.fragment_total, bulges, rule=cfg.report.needs_attention if cfg else None
    )
    out = dict(view.listing)
    for f, _o, _p in view.detectable_top:
        out[id(f)] = "yes: one of the most frequent detectable"
    for f in vs.fragments:
        out.setdefault(id(f), "no: in the detectable summary row")
    return out


def write_workbook(result: RunResult, path: Path, cfg: Config | None = None) -> None:
    """Write summary, inputs, QC checks, structures, and section states; with ``cfg``, also the
    "What was checked" table of the report (sheet "Checks")."""
    wb = Workbook()
    wb.remove(wb.active)
    a = result.assay
    _sheet(
        wb,
        "Summary",
        ["Item", "Value"],
        [
            ["Assay", a.assay_name],
            ["Review status", STATUS_LABEL[result.overall.verdict]],
            ["Mode", result.mode],
            ["Run ID", result.run_id],
            ["Generated (UTC)", result.generated_at],
            ["Tool version", result.tool["version"]],
            ["Code fingerprint (SHA-256)", result.tool.get("code_fingerprint", "not recorded")],
            [
                "Git commit",
                result.tool.get("git_commit", "not recorded")
                + (" (local changes)" if result.tool.get("git_dirty") == "yes" else ""),
            ],
            ["Inputs hash (SHA-256)", result.inputs_hash],
            ["Data sent to NCBI", "yes" if result.network_used else "no"],
            *(
                [["Exclusivity list source", result.exclusivity.source or "not determined"]]
                if result.exclusivity is not None
                else []
            ),
            *[["Rationale", line] for line in result.overall.rationale],
        ],
        None,
    )
    _sheet(
        wb,
        "Inputs",
        ["Field", "Value"],
        [
            *[
                [
                    f"{o.role} {o.name} (5'-3')" if o.name != o.role else f"{o.role} (5'-3')",
                    o.sequence,
                ]
                for o in a.amplicon_list
            ],
            *[
                [
                    f"probe {o.name} reporter / quencher / modifications"
                    if o.name != "probe"
                    else "probe reporter / quencher / modifications",
                    f"{o.reporter or ''} / {o.quencher or ''} / {', '.join(o.modifications)}",
                ]
                for o in a.probe
            ],
            ["template type", a.template_type.value],
            ["target taxid", a.target.taxid or ""],
            [
                "target excluding taxids (must not detect)",
                ", ".join(map(str, a.target.must_not_detect_taxids)),
            ],
            [
                "target excluding taxids (out of scope)",
                ", ".join(map(str, a.target.out_of_scope_taxids)),
            ],
            ["target accession", a.target.accession or ""],
            ["target gene", a.target.gene or ""],
            ["oligo source", a.oligo_source or ""],
            *[
                [f"lab evidence: {e.oligo} {e.variant}", f"{e.outcome} ({e.note})"]
                for e in a.evidence
            ],
        ],
        None,
    )
    _sheet(
        wb,
        "Oligo QC",
        ["Subject", "Check", "Value", "Unit", "Status", "Message", "Rule"],
        [
            [c.subject, c.name, c.display, c.unit, c.status.value, c.message, c.rule]
            for c in result.oligo_qc.checks
        ],
        4,
    )
    _sheet(
        wb,
        "Structures",
        [
            "Structure",
            "Kind",
            "Found",
            "Tm (°C)",
            "ΔG (kcal/mol)",
            "At (°C)",
            "Status",
            "Combinations evaluated",
        ],
        [
            [
                s.label,
                s.kind,
                "yes" if s.found else "no",
                None if s.tm_c is None else round(s.tm_c, 1),
                None if s.dg_kcal is None else round(s.dg_kcal, 2),
                s.temp_c,
                s.status.value,
                f"{s.n_evaluated}/{s.n_total}",
            ]
            for s in result.oligo_qc.structures
        ],
        6,
    )
    spec = result.specificity
    if spec is not None:
        _sheet(
            wb,
            "Off-target variants",
            ["Level", "Query", "Source", "Mismatches", "Gaps", "Clean 3' nt", "Duplex Tm (°C)",
             "ΔTm (°C)", "Sites", "Records", "Tiers", "Organisms (sites)", "Example accession",
             "Oligo", "Subject"],
            [
                [g.level, g.query, g.source, g.n_mismatch, g.n_gap, g.clean_3prime_nt,
                 None if g.tm_c is None else round(g.tm_c, 1),
                 None if g.delta_tm_c is None else round(g.delta_tm_c, 1), g.n_sites,
                 g.n_records, ", ".join(g.tiers),
                 "; ".join(f"{name} ({n})" for name, n in g.organisms),
                 g.example_site.accession, g.q_aln, g.s_aln]
                for g in group_off_target_sites(spec.sites)
            ],
            None,
        )  # fmt: skip
        _sheet(
            wb,
            "Off-target sites",
            ["Tier", "Query", "Accession", "Organism", "Strand", "Start", "End", "Level", "Source",
             "Mismatches", "Gaps", "Clean 3' nt", "Duplex Tm (°C)", "ΔTm (°C)", "Oligo", "Subject"],
            [
                [s.tier, s.query, s.accession, s.organism or "", s.orientation, s.subject_start,
                 s.subject_end, s.level, s.source, s.n_mismatch, s.n_gap, s.clean_3prime_nt,
                 None if s.tm_c is None else round(s.tm_c, 1),
                 None if s.delta_tm_c is None else round(s.delta_tm_c, 1), s.q_aln, s.s_aln]
                for s in spec.sites
            ],
            None,
        )  # fmt: skip
        _sheet(
            wb,
            "Predicted amplicons",
            ["ID", "Tier", "Accession", "Organism", "Start", "End", "Length (bp)", "Primers",
             "Class", "Probe site", "Channels", "Record", "Note"],
            [
                [a.id, a.tier, a.accession, a.organism or "", a.start, a.end, a.length, a.roles,
                 a.classification, a.probe_site or "", ", ".join(a.channels), a.record_type,
                 a.note]
                for a in spec.amplicons
            ],
            None,
        )  # fmt: skip
        _sheet(
            wb,
            "Searches",
            ["Tier", "Search", "Taxa", "RID", "Hits (per query)", "Perfect full-length hits"],
            [
                [r["tier"], r["label"], ", ".join(map(str, r["taxids"])), r.get("rid") or "",
                 str(r["n_hits"]), str(r.get("perfect_full_length", ""))]
                for r in spec.searches
            ],
            None,
        )  # fmt: skip
        from .html import hits_per_query

        _sheet(
            wb, "Hits per query",
            ["Tier", "Query", "BLAST hits", "List reached its size limit",
             "Relevant hits possibly cut", "Relevant alignments", "Assessed",
             "Cut by max_sites_per_query", "Reported down to (score)",
             "Always reported up to (mismatches, no gap)", "Search space"],
            [[q["tier"], q["query"], q["hits"], "yes" if q["list_reached"] else "no",
              "yes" if q["possibly_cut"] else "no", q["relevant"], q["assessed"],
              "yes" if q["cut_by_cap"] else "no", q["score"], q["mismatches"], q["space"]]
             for q in hits_per_query(spec)],
            None,
        )  # fmt: skip
        _sheet(  # its own name: a second "Findings" became "Findings1" (code review 2026-11-26)
            wb,
            "Specificity findings",
            ["Severity", "Topic", "Message"],
            [[f.severity, f.topic, f.message] for f in spec.findings],
            0,
        )
    excl = result.exclusivity
    if excl is not None:
        _sheet(
            wb,
            "Exclusivity",
            ["Organism", "Resolution", "Taxonomy ID", "Sites", "Best site", "Best level",
             "Predicted amplicon"],
            [
                [row.organism,
                 "target (excluded)" if row.is_target
                 else f"{row.resolution}, searched in the {row.searched_in} tier"
                 if row.searched_in else row.resolution,
                 row.taxid or "", row.n_sites, row.best_site_id or "", row.best_site_level or "",
                 row.amplicon_classification or ("no" if not row.amplicon_predicted else "")]
                for row in excl.rows
            ],
            5,
        )  # fmt: skip
    if result.taxonomy_breakdown:
        _sheet(
            wb,
            "Taxonomy breakdown",
            ["Taxonomy ID", "Scientific name", "Species", "Genus", "Family", "Sites"],
            [
                [t.taxid, t.scientific_name, t.species or "", t.genus or "", t.family or "",
                 t.n_sites]
                for t in result.taxonomy_breakdown
            ],
            None,
        )  # fmt: skip
    vs = result.variant_summary
    if vs is not None:
        _sheet(
            wb,
            "Oligo variants",
            ["Oligo", "Variant (subject, aligned)", "Changes", "Count", "Fraction (%)",
             "Mismatches", "Gaps", "Matching 3' nt", "Class", "Rule", "Class note",
             "Duplex Tm (°C)", "ΔTm (°C)",
             "ΔG (kcal/mol)", "Tm model not applicable (modifications)", "Tm <= annealing",
             "Example accession", "Example organism", "First release", "Last release"],
            [
                [o.role if row.oligo_name in ("", o.role) else f"{o.role} {row.oligo_name}",
                 row.s_aln, site_changes(row), row.count, round(row.percent, 2), row.n_mismatch,
                 row.n_gap, row.clean_3prime_nt, row.grade or "", row.grade_rule, row.grade_note,
                 _r1(row.tm_c),
                 _r1(row.delta_tm_c), _r1(row.dg_kcal), ", ".join(row.tm_not_modelled),
                 {True: "yes", False: "no"}.get(row.tm_at_or_below_annealing, ""),
                 row.example_accession, row.example_organism or "",
                 row.first_seen or "", row.last_seen or ""]
                for o in amplicon_order(vs.oligos)
                for row in o.rows
            ],
            None,
        )  # fmt: skip
        bulges = bool(result.config.get("variants", {}).get("homopolymer_bulges_detectable"))
        listed = _fragment_listing(vs, bulges, cfg)
        _sheet(
            wb,
            "Fragment variants",
            ["Outcome", "Pair rule", "Forward", "Probe", "Reverse", "Classes (F/P/R)", "Count",
             "Fraction (%)", "Mismatches (F/P/R)", "ΔTm °C (F/P/R)", "Probe per channel", "Types",
             "Assembly levels",
             "Possibly unassembled", "Example accession",
             "Example organism", "First release", "Last release", "Listed in the report"],
            [
                [*fragment_outcome(f, bulges), f.forward.s_aln, f.probe.s_aln, f.reverse.s_aln,
                 "/".join(s.grade or "" for s in (f.forward, f.probe, f.reverse)),
                 f.count, round(f.percent, 2),
                 f"{f.forward.n_mismatch + f.forward.n_gap}/{f.probe.n_mismatch + f.probe.n_gap}/"
                 f"{f.reverse.n_mismatch + f.reverse.n_gap}",
                 "/".join("" if v.delta_tm_c is None else f"{v.delta_tm_c:+.1f}"
                          for v in (f.forward, f.probe, f.reverse)),
                 "; ".join(f"{rep} {v.oligo_name}: {v.s_aln} ({v.grade or ''})"
                           for rep, v in f.channels),
                 "; ".join(f"{n} {c}" for n, c in f.organisms),
                 "; ".join(f"{n} {c}" for n, c in f.levels), f.unassembled,
                 f.example_accession, f.example_organism or "",
                 f.forward.first_seen or "", f.forward.last_seen or "", listed.get(id(f), "")]
                for f in vs.fragments
            ],
            None,
        )  # fmt: skip
        per_species = species_counts(result, bulges)
        if per_species and species_are_named(per_species):
            # the numbers of Part A's figure per species (design review, 2026-12-24)
            _sheet(
                wb,
                "Detection per species",
                ["Species", "Genomes with the whole region", "Detectable", "At risk",
                 "Likely failure", "Undetermined", "Detectable (% of judged)"],
                [[sp, c.total, c.detectable, c.at_risk, c.likely_failure, c.undetermined,
                  round(100.0 * c.detectable / c.judged, 2) if c.judged else ""]
                 for sp, c in per_species],
                None,
            )  # fmt: skip
        if vs.coverage is not None:
            c = vs.coverage
            _sheet(
                wb,
                "Variant coverage",
                ["Release year",
                 "Records listed" if c.source == "blast_partitioned" else "Assemblies listed",
                 "Assessed"],
                [[y.year, y.listed, y.assessed] for y in c.years]
                + [["Total", c.listed_total, c.assessed_total],
                   ["Region found (all 3 sites)", c.found, ""],
                   ["  ...only by the fallback search (shorter seeds)", c.found_by_fallback,
                    ", ".join(c.found_by_fallback_examples)],
                   ["Region cut by a record end" if c.source == "blast_partitioned"
                    else "Region cut by a contig end", c.contig_break, ""],
                   *[[f"  ...{r.label}", r.genomes,
                      ", ".join(r.examples)] for r in c.cut_reasons],
                   ["Region hidden by N", c.masked, ", ".join(c.masked_examples)],
                   ["Region not found", c.not_found, ", ".join(c.not_found_examples)],
                   ["  ...fragment not in the assembly (only its flank at a contig end)",
                    c.not_assembled, ", ".join(c.not_assembled_examples)],
                   ["  ...flanks present, fragment not locatable (possible escapes)",
                    c.not_located, ", ".join(c.not_located_examples)],
                   *([["  ...no sequence labelled as a plasmid", c.not_found_without_plasmid,
                       ""],
                      ["  ...plasmid sequence present, region missing (review)",
                       c.not_found_with_plasmid, ", ".join(c.not_found_with_plasmid_examples)]]
                     if c.target_on_plasmid else []),
                   ["More than one copy", c.multi_copy, ""]],
                None,
            )  # fmt: skip
            cc = c.copies
            if cc is not None and cc.genomes:
                _sheet(
                    wb,
                    "Copies and coverage",
                    ["Item", "Oligo / reporter", "Genomes", "Only this oligo", "Examples"],
                    [["Genomes assessed", "", cc.genomes, "", ""],
                     ["More than one copy", f"at most {cc.max_copies}", cc.multi_copy, "", ""],
                     ["Best copy not the first found", "", cc.best_copy_not_first, "", ""],
                     ["With a detectable copy",
                      "bulges detectable" if cc.homopolymer_bulges_detectable else "strict",
                      cc.with_detectable_copy, "", ""],
                     ["  ...strict (homopolymer bulges not detectable)", "",
                      cc.with_detectable_copy_strict, "", ""],
                     ["  ...homopolymer bulges tolerated", "", cc.with_detectable_copy_bulges,
                      "", ""],
                     ["Escapes (no detectable copy)", "", cc.escapes, "",
                      ", ".join(cc.escape_examples)],
                     ["Detectable from parts (sites on copies cut by a contig end)",
                      "counted as detected" if cc.from_parts_counted else "undetermined",
                      cc.from_parts, "", "sheet From parts"],
                     ["Copies possibly unassembled (undetermined)",
                      f"median copies of complete genomes {cc.typical_copies:g}"
                      if cc.typical_copies is not None else "rule not applied",
                      cc.unassembled, "", "sheet Unassembled"],
                     *[[f"Covers ({o.role})", o.name + (f" {o.reporter}" if o.reporter else ""),
                        o.covered, o.only, ""] for o in cc.oligos],
                     *[[f"None of the {role} oligos", "", n, "",
                        ", ".join(cc.role_none_examples.get(role, []))]
                       for role, n in cc.role_none.items()],
                     *[["Channel", ch.reporter + ": " + ", ".join(ch.probes), ch.covered, "", ""]
                       for ch in cc.channels],
                     ["Any channel", cc.probe_channels, cc.any_channel, "", ""],
                     ["All channels", "", cc.all_channels, "", ""],
                     *[[f"Assembly level {lv.level}",
                        "genomes / detectable / escapes, undetermined, possibly unassembled",
                        lv.genomes, lv.detectable,
                        f"{lv.escapes} escapes, {lv.undetermined} undetermined, "
                        f"{lv.unassembled} possibly unassembled, "
                        f"{lv.from_parts} detectable from parts"]
                       for lv in cc.by_level],
                     *_run_length_rows(cc.run_length)],
                    None,
                )  # fmt: skip
    cov_all = result.variant_summary.coverage if result.variant_summary else None
    if cov_all is not None and cov_all.copies and cov_all.copies.escape_rows:
        _sheet(
            wb, "Escapes", ["Accession", "Reason", "Failing site(s) of the best copy",
                            "Assembly level", "Copies assessed"],
            [[e.accession, e.kind, e.detail, e.assembly_level, e.copies]
             for e in cov_all.copies.escape_rows],
            None,
        )  # fmt: skip
    if cov_all is not None and cov_all.copies and cov_all.copies.unassembled_accessions:
        _sheet(
            wb, "Unassembled", ["Accession", "Note"],
            [[acc, "best copy fails; far fewer copies than complete genomes (draft): "
              "undetermined, not an escape"] for acc in cov_all.copies.unassembled_accessions],
            None,
        )  # fmt: skip
    if cov_all is not None and cov_all.copies and cov_all.copies.from_parts_accessions:
        _sheet(
            wb, "From parts", ["Accession", "Note"],
            [[acc, "every site whole on copies cut by a contig end, possibly different copies"]
             for acc in cov_all.copies.from_parts_accessions],
            None,
        )  # fmt: skip
    if channels_shown(cov_all):
        rules = SimpleNamespace(**result.config.get("inclusivity", {}))
        rows = []
        for r in cov_all.channel_results:  # type: ignore[union-attr]
            level, why = channel_verdict(r, rules, cov_all.complete)
            rows.append([
                r.name, r.reporter or "", ", ".join(r.probes), r.target_taxid, r.target_genomes,
                r.detected, r.detected_percent, r.not_detected, r.undetermined, r.no_locus,
                r.nontarget_genomes, r.signal, r.out_of_scope_genomes, r.membership_unknown,
                STATUS_LABEL[level], why, ", ".join(r.not_detected_examples),
                ", ".join(r.signal_examples),
            ])  # fmt: skip
        _sheet(
            wb, "Channels",
            ["Channel", "Reporter", "Probes", "Taxid", "Target genomes", "Detected",
             "Detected %", "Not detected", "Undetermined", "Drafts without region",
             "Other genomes", "Signal in other genomes", "Out of scope (information)",
             "Lineage unknown", "Status", "Why", "Not detected (examples)", "Signal (examples)"],
            rows, 14,
        )  # fmt: skip
    incl = result.inclusivity
    if incl is not None and incl.oligos:
        _sheet(
            wb,
            "Inclusivity",
            ["Oligo", "Year", "Population", "Sample size", "Perfect", "1 mismatch",
             "2+ mismatch/gap", "3' mismatch", "Fetch failed", "Detectable (class)",
             "At risk", "Likely failure", "Indeterminate"],
            [
                [o.role, w.year, w.population_size if w.population_size is not None else "",
                 w.sample_size, w.n_perfect, w.n_one_mismatch, w.n_two_plus_mismatch,
                 w.n_three_prime_mismatch, w.n_fetch_failed,
                 "" if w.n_detectable is None else w.n_detectable,
                 w.n_by_grade.get("at_risk", ""), w.n_by_grade.get("likely_failure", ""),
                 w.n_by_grade.get("indeterminate", "")]
                for o in incl.oligos
                for w in o.windows
            ]
            + [
                ["whole fragment", f.year,
                 f.population_size if f.population_size is not None else "", f.with_region,
                 "", "", "", "", "", f.detectable, f.at_risk, f.likely_failure, f.undetermined]
                for f in incl.fragment_years
            ]
            + [
                ["whole fragment, by collection year", f.label or f.year, "", f.with_region,
                 "", "", "", "", "", f.detectable, f.at_risk, f.likely_failure, f.undetermined]
                for f in (
                    [*incl.collection.years, incl.collection.earlier, incl.collection.undated,
                     incl.collection.not_read]
                    if incl.collection is not None else []
                )
            ],
            None,
        )  # fmt: skip
    from .figures import mismatch_rows

    positions = mismatch_rows(result)
    if positions:
        _sheet(
            wb, "Mismatch positions",
            ["Oligo", "Base (5'->3')", "Position from 3' end", "Oligo base", "Genomes judged",
             "Genomes with a mismatch", "Site tolerated", "Site at risk", "Site likely failure",
             "Site indeterminate", "Genomes with a gap"],
            positions, None,
        )  # fmt: skip
    from ..config import load_config
    from .html import _flat, _plain

    defaults = _flat(load_config().model_dump(mode="json"))
    _sheet(
        wb, "Configuration", ["Setting", "Value", "Default", "Differs"],
        [[k, _plain(v), _plain(defaults.get(k, "")), "yes" if defaults.get(k) != v else ""]
         for k, v in _flat(result.config).items()],
        None,
    )  # fmt: skip
    _sheet(
        wb,
        "Sections",
        ["Section", "State", "Status", "Note"],
        [[s.title, s.state, _section_status(result, s), s.note] for s in result.sections],
        2,
    )
    if cfg is not None:
        from .html import _search_rows  # the report's own grouping of the searches
        from .summary import summary_rows

        spec = result.specificity
        overview = spec_overview(spec, a, _search_rows(spec)) if spec is not None else []
        _sheet(
            wb,
            "Checks",
            ["What was checked", "Scope", "Result", "Status", "Why"],
            [
                [r.check, r.scope, r.result, r.label, r.reason]
                for r in summary_rows(result, cfg, overview)
            ],
            3,
        )  # fmt: skip
    _sheet(wb, "Findings", ["Finding"], [[line] for line in result.overall.rationale], None)
    wb.save(path)
