"""Turn assessed sites and predicted products into findings and a transparent verdict.

Severities come from ``specificity.severity`` in the configuration. Evidence that is missing (a
saturated hit list, a truncated assessment, a window that could not be fetched) is reported as
INCOMPLETE and never as a pass. Precedence: FAIL > INCOMPLETE > WARN > PASS.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable

from ..config import SpecificitySettings
from ..search.planner import OUT_OF_SCOPE_TIER
from ..verdict import Verdict
from .closest import closest_key
from .models import AmpliconResult, Finding, SiteResult, TierCount


def verdict_of(findings: Iterable[Finding], topics: set[str] | None = None) -> Verdict:
    """Combine findings (optionally only some topics) into a verdict."""
    chosen = [f for f in findings if topics is None or f.topic in topics]
    severities = {f.severity for f in chosen}
    if "FAIL" in severities:
        return Verdict.FAIL
    if "INCOMPLETE" in severities:
        return Verdict.INCOMPLETE
    if "WARN" in severities:
        return Verdict.WARN
    return Verdict.PASS


def unsearched_tiers(rules: SpecificitySettings, searched: Iterable[str]) -> list[str]:
    """The required tiers (``off_target_tiers``) no search covered, waived ones left out."""
    seen = set(searched)
    return [t for t in rules.off_target_tiers if t not in seen and t not in rules.tier_waivers]


def describe_site(s: SiteResult) -> str:
    """One-line description of a site for messages."""
    tm = ""
    if s.tm_c is not None:
        delta = f", {s.delta_tm_c:+.1f} °C vs perfect" if s.delta_tm_c is not None else ""
        tm = f", duplex Tm {s.tm_c:.1f} °C{delta}"
    partial = f", {s.n_unaligned} nt unaligned (worst case)" if s.n_unaligned else ""
    return (
        f"{s.role} on {s.accession} ({s.organism or 'unknown organism'}): "
        f"{s.n_mismatch} mismatch(es), {s.n_gap} gap(s), {s.clean_3prime_nt} clean 3' nt"
        f"{tm}{partial}"
    )


def _patterns(members: list[AmpliconResult], site_by_id: dict[str, SiteResult]) -> str:
    """How many distinct products these are by the sequences under the oligos (both primer
    sites and the probe site as aligned): many records of one lineage are one pattern (tiers
    review 2026-11-20, F4). Empty for a single product."""
    if len(members) < 2:
        return ""
    n = distinct_patterns(members, site_by_id)
    return f"; {n} distinct amplicon pattern(s) by the sequences under the oligos"


def distinct_patterns(members: list[AmpliconResult], site_by_id: dict[str, SiteResult]) -> int:
    """Products counted by the sequences under the oligos (both primer sites and the probe site
    as aligned): many records of one lineage are one pattern (F4)."""

    def aln(i: str | None) -> str:
        s = site_by_id.get(i) if i else None
        return s.s_aln if s else ""

    return len({(aln(a.left_site), aln(a.right_site), aln(a.probe_site)) for a in members})


def amplicon_cut_message(tier: str, limit: int) -> str:
    """The plain words for a tier whose amplicon list reached ``max_amplicons`` (user,
    2026-11-25: "product list cut at max_amplicons, not bounded" was not clear)."""
    return (
        f"Tier '{tier}': the search found more amplicons than the limit of {limit:,} "
        f"(specificity.max_amplicons, per tier), so only the first {limit:,} were listed and "
        "checked for the probe."
    )


def _closest(sites: list[SiteResult]) -> SiteResult:
    return min(sites, key=closest_key)  # one rule with the report (code review 2026-11-26)


def build_findings(
    *,
    sites: list[SiteResult],
    amplicons: list[AmpliconResult],
    site_by_id: dict[str, SiteResult],
    counts: list[TierCount],
    saturated: list[tuple[str, str, str]],
    off_tiers_seen: list[str],
    intended_target: dict[str, int],
    target_searched: bool,
    oligo_roles: dict[str, str] | None = None,
    n_primer_only: int,
    n_fetch_failed: int,
    n_fetch_failed_out_of_scope: int = 0,
    amplicons_truncated: bool | set[str],
    rules: SpecificitySettings,
) -> list[Finding]:
    """All findings, most severe first within each topic.

    Findings of the out-of-scope tier (``target.taxa`` with role out_of_scope) are information
    only. A critical primer site that forms no predicted product counts as
    ``primer_site_critical_no_product`` (off-target priming without a product).
    """
    sev = rules.severity
    out: list[Finding] = []
    in_product = {i for a in amplicons for i in (a.left_site, a.right_site)}

    def judged(tier: str, severity: str) -> str:
        return "INFO" if tier == OUT_OF_SCOPE_TIER else severity

    scope = f"Off-target tiers assessed: {', '.join(off_tiers_seen) or 'none'}."
    not_searched = unsearched_tiers(rules, off_tiers_seen)
    if not_searched:
        scope += (
            f" Configured off-target tiers not searched in this run: {', '.join(not_searched)}."
        )
    out.append(Finding(severity="INFO", message=scope, topic="search"))
    if not_searched:
        # missing evidence, with the same precedence as every other gap: it outranks Review and
        # yields only to Exceeds limit (tiers review 2026-11-20, F7: it only kept No flags away)
        out.append(
            Finding(
                severity="INCOMPLETE",
                message=(
                    f"Configured off-target tier(s) not searched: {', '.join(not_searched)} "
                    "(specificity.off_target_tiers); what they cover is not assessed."
                ),
                topic="search",
                short="configured tier(s) not searched",
                about=", ".join(not_searched),
            )
        )
    for tier, why in sorted(rules.tier_waivers.items()):
        if tier not in off_tiers_seen:
            out.append(
                Finding(
                    severity="INFO",
                    message=f"Tier '{tier}' waived (specificity.tier_waivers): {why}",
                    topic="search",
                )
            )
    if not [t for t in off_tiers_seen if t != OUT_OF_SCOPE_TIER]:
        out.append(
            Finding(
                severity="INCOMPLETE",
                message="No off-target tier was searched, so specificity cannot be assessed.",
                topic="search",
                short="no off-target tier searched",
            )
        )

    by_tier: dict[str, list[str]] = defaultdict(list)
    for tier, label, _note in saturated:
        by_tier[tier].append(label)
    for tier, labels in by_tier.items():
        out.append(
            Finding(
                severity=judged(tier, "INCOMPLETE"),
                message=(
                    f"Tier '{tier}': the BLAST hit list is saturated for "
                    f"{', '.join(sorted(labels))}; relevant hits may be missing. Reduce the "
                    "taxa per search or raise the hit-list size."
                ),
                topic="search",
                short="BLAST hit list full for {about}; relevant hits may be missing "
                "(search.hitlist_size)",
                tier=tier,
                about=", ".join(sorted(labels)),
            )
        )
    for c in counts:
        if c.truncated:
            out.append(
                Finding(
                    severity=judged(c.tier, "INCOMPLETE"),
                    message=(
                        f"Tier '{c.tier}', {c.query}: {c.hsps_relevant} relevant alignments, "
                        f"only the {c.sites_assessed} strongest were assessed "
                        "(max_sites_per_query)."
                    ),
                    topic="search",
                    # the count goes with the oligo, so that the cuts of one tier make one line
                    # (S. aureus, 2026-11-30: four sign-off lines that differed only by it)
                    short="Only the strongest alignments checked for {about} "
                    "(max_sites_per_query); weaker ones not assessed",
                    tier=c.tier,
                    about=f"{c.query} ({c.sites_assessed:,})",
                )
            )
    if n_fetch_failed:
        out.append(
            Finding(
                severity="INCOMPLETE",
                message=(
                    f"{n_fetch_failed} sequence window(s) could not be fetched; those hits were "
                    "assessed with worst-case assumptions and should be re-checked."
                ),
                topic="search",
                short=f"{n_fetch_failed} sequence window(s) not fetched, assessed worst case",
            )
        )
    if n_fetch_failed_out_of_scope:
        out.append(
            Finding(
                severity="INFO",
                message=(
                    f"Tier '{OUT_OF_SCOPE_TIER}': {n_fetch_failed_out_of_scope} sequence "
                    "window(s) could not be fetched; those hits were assessed with worst-case "
                    "assumptions (information only)."
                ),
                topic="search",
            )
        )

    # ---- site findings
    groups: dict[tuple[str, str, str, bool], list[SiteResult]] = defaultdict(list)
    for s in sites:
        if s.level == "minor":
            continue
        kind = "probe" if s.role == "probe" else "primer"
        # warning sites split by amplicon too, as critical ones are (user, 2026-11-25: the
        # report counts primer sites without an amplicon, the amplicons count the others)
        product = kind == "primer" and s.id in in_product
        groups[(s.tier, kind, s.level, product)].append(s)
    for (tier, kind, level, product), members in sorted(groups.items()):
        if kind == "primer" and level == "critical":
            severity = sev.primer_site_critical if product else sev.primer_site_critical_no_product
            what = "in a predicted amplicon" if product else "forming no predicted amplicon"
            label = f"{level} {kind} site(s) {what}"
        elif kind == "primer":
            what = "in a predicted amplicon" if product else "forming no predicted amplicon"
            severity, label = sev.primer_site_warning, f"{level} {kind} site(s) {what}"
        else:
            severity = sev.probe_site_critical if level == "critical" else "INFO"
            label = f"{level} {kind} site(s) (a probe gives signal only inside an amplicon)"
        closest = _closest(members)
        if kind == "primer":
            what_kind = f"primer_{level}_product" if product else f"primer_{level}_no_product"
        else:
            what_kind = f"{kind}_{level}"
        out.append(
            Finding(
                severity=judged(tier, severity),
                message=(
                    f"Tier '{tier}': {len(members)} {label}; closest: {describe_site(closest)}."
                ),
                topic="sites",
                tier=tier,
                kind=what_kind,
                count=len(members),
                site=closest.id,
            )
        )

    # ---- amplicon findings
    by_class: dict[tuple[str, str], list[AmpliconResult]] = defaultdict(list)
    for a in amplicons:
        by_class[(a.tier, a.classification)].append(a)
    for (tier, cls), members in sorted(by_class.items()):
        first = members[0]
        left, right = site_by_id.get(first.left_site), site_by_id.get(first.right_site)
        detail = ""
        if left and right:
            detail = (
                f" (e.g. {first.length} bp on {first.accession}, {first.organism or 'unknown'}; "
                f"{first.roles} with {left.n_mismatch}+{right.n_mismatch} mismatches)"
            )
        detail += _patterns(members, site_by_id)
        if cls == "likely_detected":
            out.append(
                Finding(
                    severity=judged(tier, sev.amplicon_likely_detected),
                    message=(
                        f"Tier '{tier}': {len(members)} predicted off-target amplicon(s) that both "
                        f"primers and the probe should give signal for{detail}."
                    ),
                    topic="amplicons",
                    tier=tier,
                    kind="products_detected",
                    count=len(members),
                )
            )
        else:
            out.append(
                Finding(
                    severity=judged(tier, sev.amplicon_not_detected),
                    message=(
                        f"Tier '{tier}': {len(members)} predicted off-target amplicon(s) "
                        "amplified by both primers but unlikely to be detected by the probe"
                        f"{detail}."
                    ),
                    topic="amplicons",
                    tier=tier,
                    kind="products_not_detected",
                    count=len(members),
                )
            )
    cut = (
        sorted(amplicons_truncated) if isinstance(amplicons_truncated, set)
        else (["all tiers"] if amplicons_truncated else [])
    )  # fmt: skip
    for tier in cut:
        out.append(
            Finding(
                severity=judged(tier, "INCOMPLETE"),
                message=amplicon_cut_message(tier, rules.max_amplicons),
                topic="amplicons",
                short=f"Amplicon list stopped at {rules.max_amplicons:,} (max_amplicons)",
                tier=tier,
                kind="amplicon_list_cut",
            )
        )
    if n_primer_only:
        out.append(
            Finding(
                severity="INFO",
                message=(
                    f"{n_primer_only} primer site(s) at warning or critical level formed no "
                    "amplicon (no facing primer site within the maximum amplicon size)."
                ),
                topic="amplicons",
                kind="primer_only_summary",  # the products paragraph says it
            )
        )
    if target_searched:
        # hits per oligo name (degenerate variants summed); a role is missing only when none of
        # its oligos (alternatives in the mix) has a perfect hit
        roles = oligo_roles or {r: r for r in ("forward", "reverse", "probe")}
        per_oligo: dict[str, int] = dict.fromkeys(roles, 0)
        for label, n in intended_target.items():
            name = re.sub(r"_v\d+$", "", label)
            per_oligo[name] = per_oligo.get(name, 0) + n
        per_role: dict[str, int] = dict.fromkeys(("forward", "reverse", "probe"), 0)
        for name, n in per_oligo.items():
            role = roles.get(name, name)
            per_role[role] = per_role.get(role, 0) + n
        missing = sorted(r for r in ("forward", "reverse", "probe") if per_role.get(r, 0) == 0)
        shown = ", ".join(f"{k} {v}" for k, v in per_oligo.items())
        out.append(
            Finding(
                severity="INFO" if not missing else "WARN",
                message=(
                    f"Intended target: hits with a perfect full-length match per oligo: {shown}."
                    if not missing
                    else (
                        "Intended target: no perfect full-length hit for "
                        f"{', '.join(missing)} (hits per oligo: {shown}). The assay may not match "
                        "its intended target exactly, the target taxon may be wrong, or the hit "
                        "list was cut; check before relying on any other result."
                    )
                ),
                topic="search",
            )
        )
    return out
