"""Part A per species (design review, 2026-12-24, step A, user: "Build step A"): detection per
species, a compact year figure, and the off-target species with an amplicon."""

from __future__ import annotations

from types import SimpleNamespace as NS

from openpyxl import load_workbook

from qpcr_assay_check.config import load_config
from qpcr_assay_check.report import figures
from qpcr_assay_check.report.html import offtarget_species, render_report

from .test_multi_copy import run_report_result


def test_organism_names_are_grouped_by_species():
    name = figures.species_name
    assert name("Campylobacter fetus subsp. venerealis") == "Campylobacter fetus"
    assert name("Campylobacter jejuni subsp. jejuni 55037") == "Campylobacter jejuni"
    assert name("Campylobacter sp. P0109") == "Campylobacter sp."
    assert name("Candidatus Arcobacter sulfidicus") == "Arcobacter sulfidicus"
    assert name("Influenza A virus (A/swine/Iowa/46519-1/2007(H1N1))") == "Influenza A virus"
    assert name("uncultured Campylobacter sp.") == "Campylobacter sp."


def _site(grade):
    return NS(grade=grade, n_mismatch=0, grade_rule="", note="")


def _result(fragments):
    vs = NS(fragments=fragments)
    return NS(variant_summary=vs)


def test_each_species_is_counted_by_the_outcome_of_its_combination():
    ok, bad = _site("perfect"), _site("likely_failure")
    frags = [
        NS(forward=ok, probe=ok, reverse=ok, count=1000, unassembled=0,
           organisms=[("Campylobacter jejuni", 700), ("Campylobacter coli", 300)]),
        NS(forward=ok, probe=bad, reverse=ok, count=100, unassembled=10,
           organisms=[("Campylobacter fetus subsp. venerealis", 60),
                      ("Campylobacter fetus subsp. fetus", 40)]),
    ]  # fmt: skip
    rows = dict(figures.species_counts(_result(frags), bulges=False))
    assert list(rows) == ["Campylobacter jejuni", "Campylobacter coli", "Campylobacter fetus"]
    fetus = rows["Campylobacter fetus"]
    # the 10 possibly unassembled drafts are undetermined, not likely failure
    assert (fetus.likely_failure, fetus.undetermined, fetus.detectable) == (90, 10, 0)
    assert rows["Campylobacter jejuni"].detectable == 700


def test_the_species_figure_needs_two_species_and_shortens_one_genus():
    ok = _site("perfect")
    aureus = [("Staphylococcus aureus", 4), ("Staphylococcus aureus M0239", 1)]
    one = [NS(forward=ok, probe=ok, reverse=ok, count=5, unassembled=0, organisms=aureus)]
    cfg = load_config()
    assert figures.species_bars(_result(one), cfg) is None
    two = [NS(forward=ok, probe=ok, reverse=ok, count=5, unassembled=0,
              organisms=[("Campylobacter jejuni", 4), ("Campylobacter coli", 1)])]  # fmt: skip
    svg = str(figures.species_bars(_result(two), cfg))
    assert ">C. jejuni<" in svg and ">C. coli<" in svg and "Genus Campylobacter" in svg


def test_part_a_puts_the_years_before_the_window_into_one_bar(tmp_path):
    result, cfg = run_report_result(tmp_path), load_config()
    svg = figures.year_bars(result, cfg)
    if svg is None:  # the fixture has no status window
        return
    w = figures.window(result, cfg)
    labels = [lb for lb in charts_labels(str(svg)) if lb.isdigit()]
    assert all(int(lb) >= w.first for lb in labels)


def charts_labels(svg):
    import re

    return re.findall(r'text-anchor="end" fill="#17222D">([^<]+)</text>', svg)


def test_off_target_species_with_amplicons_come_first_by_probe_detections():
    def pg(species, detected, amplicons, tier="near_neighbours"):
        return NS(tier=tier, species=species, n_detected=detected, n_products=amplicons,
                  records={f"r{i}" for i in range(amplicons)})  # fmt: skip

    groups = [pg("Arcobacter vandammei", 0, 2), pg("Helicobacter winghamensis", 30, 32),
              pg("Helicobacter turcicus", 12, 12),
              pg("Something", 9, 9, tier="out_of_scope")]  # fmt: skip
    sites = [NS(tier="near_neighbours", species="Helicobacter winghamensis",
                levels={"critical": 5, "warning": 2})]  # fmt: skip
    ot = offtarget_species(groups, sites)
    assert [x["species"] for x in ot["rows"]] == [
        "Helicobacter winghamensis", "Helicobacter turcicus", "Arcobacter vandammei"
    ]  # fmt: skip
    assert ot["rows"][0]["critical"] == 5 and ot["more"] is None


def test_the_workbook_has_detection_per_species(tmp_path):
    from qpcr_assay_check.report.xlsx import write_workbook

    result = run_report_result(tmp_path)
    write_workbook(result, tmp_path / "r.xlsx", load_config())
    ws = load_workbook(tmp_path / "r.xlsx")["Detection per species"]
    assert [c.value for c in ws[1]][:3] == [
        "Species",
        "Genomes with the whole region",
        "Detectable",
    ]
    html = render_report(result, load_config())
    part_a = html[: html.index('<div class="part-b">')]
    assert "<h3>Off-target amplicons per species</h3>" in part_a  # the fixture has amplicons


def test_the_example_amplicon_comes_from_the_species_the_probe_detects_most():
    """Second design review, 2026-12-24: a species with 1 amplicon stood for 59 detected."""
    from qpcr_assay_check.report.html import _amplicon_line

    def amp(acc, organism, length):
        return NS(tier="near_neighbours", classification="likely_detected", accession=acc,
                  organism=organism, length=length)  # fmt: skip

    amps = [amp("AF497811.1", "Helicobacter sp. J2103", 60),
            *(amp(f"AF2469{i}.1", "Helicobacter winghamensis", 66) for i in range(3))]  # fmt: skip
    spec = NS(amplicons=amps)
    f = NS(kind="products_detected", tier="near_neighbours", count=4)
    line = _amplicon_line(spec, f)
    assert "Helicobacter winghamensis" in line and "J2103" not in line


def test_an_unnamed_species_is_labelled_so():
    ok = _site("perfect")
    orgs = [("Campylobacter jejuni", 4), ("Campylobacter sp. P0109", 2),
            ("uncultured Campylobacter sp.", 1)]  # fmt: skip
    frags = [NS(forward=ok, probe=ok, reverse=ok, count=7, unassembled=0, organisms=orgs)]
    svg = str(figures.species_bars(_result(frags), load_config()))
    assert ">species not named<" in svg and "C. sp." not in svg


def test_part_a_figures_have_headings_and_one_font(tmp_path):
    html = render_report(run_report_result(tmp_path), load_config())
    part_a = html[: html.index('<div class="part-b">')]
    assert "<h3>Target detection per " in part_a
    assert '<p class="lead">The status marks where' in part_a
    assert "p.lead, ul.decide { font-family: var(--sans); }" in html
