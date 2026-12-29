"""Input data model: the assay definition, plus the shared PASS/WARN/FAIL status type."""

from __future__ import annotations

import re
from collections.abc import Iterable
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .oligo import iupac

MIN_OLIGO_LENGTH = 10
MAX_OLIGO_LENGTH = 60  # primer3's thermodynamic alignment supports sequences up to 60 nt
MIN_AMPLICON_LENGTH = 30

# RefSeq (NC_045512.2, NZ_CP012345.1) and INSDC (MN908947.3) accession formats.
_ACCESSION_RE = re.compile(r"^(?:[A-Z]{2}_)?[A-Z]{0,6}\d{5,9}(?:\.\d+)?$")


class Status(StrEnum):
    """Result of a single check. INFO carries a value but never affects a verdict."""

    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"
    INFO = "INFO"

    @property
    def rank(self) -> int:
        """Severity ordering used to combine statuses."""
        return {"INFO": 0, "PASS": 1, "WARN": 2, "FAIL": 3}[self.value]


def worst(statuses: Iterable[Status]) -> Status:
    """Most severe status; INFO if there are no statuses (nothing was scored)."""
    return max(statuses, key=lambda s: s.rank, default=Status.INFO)


class TemplateType(StrEnum):
    """Nucleic acid the assay detects; RNA implies a reverse-transcription step."""

    DNA = "DNA"
    RNA = "RNA"


TaxonRole = Literal["must_not_detect", "out_of_scope"]


def _check_accession(v: str | None) -> str | None:
    if v is None:
        return None
    v = v.strip().upper()
    if not _ACCESSION_RE.match(v):
        raise ValueError(
            f"'{v}' does not look like an NCBI accession (expected e.g. NC_045512.2 or MN908947.3)"
        )
    return v


class TargetTaxon(BaseModel):
    """A taxon inside the target taxon that is not part of the intended target.

    ``must_not_detect`` (e.g. the rhinoviruses inside the genus Enterovirus): searched as near
    neighbours, and a product there counts against the specificity verdict.
    ``out_of_scope`` (e.g. animal enteroviruses for a human diagnostic assay): searched and
    reported ("also detects"), but information only, not part of the verdict.
    Both are left out of the target search, inclusivity and the variant analysis.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    taxid: int = Field(gt=0, description="NCBI Taxonomy ID (with its descendants)")
    role: TaxonRole = "must_not_detect"
    reason: str = Field(default="", max_length=300, description="why, shown in the report")


class OffTargetExclusion(BaseModel):
    """A taxon left out of every off-target search, with the reason (rotavirus A, 2026-12-29:
    NCBI files rotavirus A records named "Porcine rotavirus" (10913) under rotavirus C, so the
    rotavirus C near-neighbour search found 29 "off-target" amplicons that are the target).
    A tier taxon that contains it is searched with ``NOT`` it; the report's Searches table
    names it and the reason. Its records are not assessed at all: for records filed under the
    wrong taxon, not to hide a real cross-reaction."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    taxid: int = Field(gt=0, description="NCBI Taxonomy ID (with its descendants)")
    name: str = Field(default="", max_length=120, description="organism name, for the report")
    reason: str = Field(min_length=1, max_length=400, description="why, shown in the report")


class Target(BaseModel):
    """Intended target of the assay. At least a taxonomy ID or a reference accession is needed."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    taxid: int | None = Field(default=None, gt=0, description="NCBI Taxonomy ID")
    accession: str | None = Field(default=None, description="Reference accession, e.g. NC_045512.2")
    gene: str | None = None
    exclude_taxids: list[int] = Field(
        default_factory=list,
        description="short form of 'taxa' with role must_not_detect (kept for existing files; "
        "moved into 'taxa' on loading)",
    )
    taxa: list[TargetTaxon] = Field(
        default_factory=list,
        description="taxa inside the target taxon that are not the intended target, each with "
        "a role (must_not_detect | out_of_scope) and a reason",
    )

    @field_validator("accession")
    @classmethod
    def _check_accession(cls, v: str | None) -> str | None:
        return _check_accession(v)

    @model_validator(mode="after")
    def _need_taxid_or_accession(self) -> Target:
        if self.taxid is None and self.accession is None:
            raise ValueError("give at least one of 'taxid' or 'accession'")
        if any(t <= 0 for t in self.exclude_taxids):
            raise ValueError("'exclude_taxids' must be positive taxonomy IDs")
        listed = {x.taxid for x in self.taxa}
        if len(listed) != len(self.taxa):
            raise ValueError("a taxid is listed twice in 'taxa'")
        both = sorted(listed & set(self.exclude_taxids))
        if both:
            raise ValueError(
                f"taxid(s) {', '.join(map(str, both))} are in both 'exclude_taxids' and "
                "'taxa'; list each once (in 'taxa', with its role)"
            )
        taxa = [*self.taxa, *(TargetTaxon(taxid=t) for t in sorted(set(self.exclude_taxids)))]
        if taxa:
            if self.taxid is None:
                raise ValueError("'taxa' / 'exclude_taxids' need the target's 'taxid'")
            if self.taxid in {x.taxid for x in taxa}:
                raise ValueError(
                    "'taxa' / 'exclude_taxids' must not contain the target's own taxid"
                )
        self.taxa = sorted(taxa, key=lambda x: x.taxid)
        self.exclude_taxids = []  # moved into 'taxa'
        return self

    @property
    def excluded_taxids(self) -> list[int]:
        """Every taxon left out of the target (both roles), sorted."""
        return [x.taxid for x in self.taxa]

    @property
    def must_not_detect_taxids(self) -> list[int]:
        return [x.taxid for x in self.taxa if x.role == "must_not_detect"]

    @property
    def out_of_scope_taxids(self) -> list[int]:
        return [x.taxid for x in self.taxa if x.role == "out_of_scope"]


def _clean_oligo(value: Any, label: str) -> str:
    """Normalise and validate an oligo sequence, with actionable error messages."""
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a text sequence")
    seq = iupac.normalise(value)
    if not seq:
        raise ValueError(f"{label} is empty")
    invalid = iupac.find_invalid(seq)
    if invalid:
        hints = []
        if any(c == "U" for _, c in invalid):
            hints.append("write oligos as DNA (T instead of U), also for RNA targets")
        if any(c != "U" for _, c in invalid):
            hints.append(
                "put dye/quencher/modification names in probe_reporter, probe_quencher or "
                "probe_modifications, not in the sequence"
            )
        hint = f" ({'; '.join(hints)})" if hints else ""
        raise ValueError(
            f"{label} contains characters that are not IUPAC nucleotide codes: "
            f"{iupac.describe_invalid(invalid)}{hint}"
        )
    if len(seq) < MIN_OLIGO_LENGTH:
        raise ValueError(
            f"{label} is {len(seq)} nt, too short to evaluate (minimum {MIN_OLIGO_LENGTH})"
        )
    if len(seq) > MAX_OLIGO_LENGTH:
        raise ValueError(
            f"{label} is {len(seq)} nt; structure calculations support at most "
            f"{MAX_OLIGO_LENGTH} nt"
        )
    return seq


ROLES = ("forward", "reverse", "probe")
# config.yaml sections an assay file may set for itself under 'settings:'; 'ncbi' (servers,
# throttling, cache) and 'report' stay lab-wide
ASSAY_SETTING_SECTIONS = (
    "reaction", "oligo", "thresholds", "search", "specificity", "organisms", "inclusivity",
    "variants",
)  # fmt: skip
_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,39}$")
_DEGENERATE_SUFFIX = re.compile(r"_v\d+$")  # reserved: labels of degenerate expansions


class Oligo(BaseModel):
    """One named oligo of the reaction mix. Several oligos can share a role (alternatives)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str
    sequence: str
    role: str = Field(default="", description="forward, reverse or probe; set by the assay")
    reporter: str | None = Field(default=None, description="probes: reporter dye (e.g. FAM)")
    quencher: str | None = Field(default=None, description="probes: quencher")
    modifications: list[str] = Field(
        default_factory=list, description="probes: modifications such as MGB, LNA, ZEN"
    )

    @field_validator("modifications", mode="before")
    @classmethod
    def _mods(cls, v: Any) -> list[str]:
        return _modification_list(v)

    def has_mgb(self) -> bool:
        """An MGB probe: MGB declared as a modification, or named in the reporter or quencher
        (e.g. "MGBNFQ", "NFQ-MGB"). Grading follows the same reading as the Tm warning, so a
        quencher named MGB is never graded by the far more lenient unmodified-probe rules
        (whole-project review, 2026-11-17, P5)."""
        labels = f"{self.reporter or ''} {self.quencher or ''}".upper()
        return any(m.upper() == "MGB" for m in self.modifications) or "MGB" in labels

    def declared_modifications(self, unreliable_tokens: Iterable[str]) -> list[str]:
        """Modifications that make nearest-neighbour Tm unreliable (declared or in dye names)."""
        found: dict[str, None] = dict.fromkeys(self.modifications)
        labels = f"{self.reporter or ''} {self.quencher or ''}".upper()
        for token in unreliable_tokens:
            if token in labels:
                found[token] = None
        return list(found)


class LabEvidence(BaseModel):
    """A wet-lab result for one oligo variant (advisor subagent, 2026-09-26): genomes with this
    exact site variant take the laboratory's outcome instead of the in silico class."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    oligo: str = Field(description="the oligo's name, as in forward/reverse/probe")
    variant: str = Field(
        min_length=5,
        description="the site as the report's variant tables write it against the oligo: '.' "
        "for a matching base, the genome's base for a mismatch, '-' for a gap",
    )
    outcome: Literal["detected", "not_detected"]
    note: str = Field(min_length=1, description="what was tested, and the lab's reference")

    @field_validator("variant")
    @classmethod
    def _variant(cls, v: str) -> str:
        v = v.upper()
        if not re.fullmatch(r"[.ACGTRYSWKMBDHVN-]+", v):
            raise ValueError(
                "variant: use '.', '-' and base letters, exactly as the report writes the site"
            )
        return v


class ReferenceAmplicon(BaseModel):
    """A reference amplicon (sense strand); several when lineages differ too much for one."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str
    sequence: str

    @field_validator("sequence", mode="before")
    @classmethod
    def _seq(cls, v: Any) -> str:
        return _clean_amplicon(v)


def _unique(what: str, names: list[str]) -> None:
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        raise ValueError(f"{what}: name(s) {', '.join(dup)} used twice")


def _modification_list(v: Any) -> list[str]:
    if v is None:
        return []
    if isinstance(v, str):
        v = re.split(r"[,;]", v)
    seen: dict[str, None] = {}
    for item in v:
        token = str(item).strip().upper()
        if token:
            seen[token] = None
    return list(seen)


def _clean_amplicon(v: Any) -> str:
    if not isinstance(v, str):
        raise ValueError("a reference amplicon must be a text sequence")
    seq = iupac.normalise(v)
    invalid = iupac.find_invalid(seq)
    if invalid:
        raise ValueError(
            f"reference amplicon contains non-IUPAC characters: {iupac.describe_invalid(invalid)}"
        )
    if len(seq) < MIN_AMPLICON_LENGTH:
        raise ValueError(f"reference amplicon is only {len(seq)} nt")
    return seq


def _oligo_entries(role: str, v: Any) -> list[dict[str, Any]]:
    """A role's value as a list of oligo dicts: a sequence, one {name, sequence}, or a list."""
    items = v if isinstance(v, list) else [v]
    if not items:
        raise ValueError(f"{role}: give at least one oligo")
    out: list[dict[str, Any]] = []
    for item in items:
        if isinstance(item, str):
            item = {"sequence": item}
        if not isinstance(item, dict):
            raise ValueError(
                f"{role}: each oligo is a sequence or a mapping with name and sequence"
            )
        item = dict(item)
        if not item.get("name"):
            if len(items) > 1:
                raise ValueError(f"{role}: give every oligo a name when there are several")
            item["name"] = role
        label = f"{role} '{item['name']}'" if len(items) > 1 or item["name"] != role else role
        if "sequence" not in item:
            raise ValueError(f"{label}: 'sequence' is missing")
        item["sequence"] = _clean_oligo(item["sequence"], f"{label} sequence")
        item["role"] = role
        out.append(item)
    return out


LocusSource = Literal["datasets", "blast_partitioned", "none"]


class Locus(BaseModel):
    """One amplified region of the mix: its primers, the probes inside its product, and the
    reference fragment(s) the variant analysis looks for (overhaul step 1, 2026-09-29).

    An assay file without 'loci' has one, made of every oligo of the mix, the assay's
    reference_amplicons and its target. Several loci describe a multiplex: e.g. two targets in
    one tube, each with its own primers and reference fragment.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=60)
    primers: list[str] = Field(description="names of this locus's forward and reverse primers")
    probes: list[str] = Field(description="names of the probes that bind inside its product")
    references: list[ReferenceAmplicon] = Field(
        default_factory=list,
        description="reference fragment(s) of this region (sense strand), one per lineage",
    )
    context_accession: str | None = Field(
        default=None,
        description="a record holding the reference fragment exactly; the sequence on either "
        "side of it anchors copies whose fragment diverged or is cut (default: the target "
        "accession)",
    )
    scan_taxid: int | None = Field(
        default=None, gt=0, description="genomes searched for this locus (default: target taxid)"
    )
    source: LocusSource | None = Field(
        default=None,
        description="where its genomes come from: datasets, blast_partitioned, or none (no "
        "variant analysis, e.g. an internal control); default: settings variants.source",
    )

    @field_validator("context_accession")
    @classmethod
    def _accession(cls, v: str | None) -> str | None:
        return _check_accession(v)


class Channel(BaseModel):
    """One detection channel: the probes read with one reporter dye, and the taxon they are
    meant to detect (overhaul step 1). Without 'channels', each reporter of the mix is one
    channel with the assay's target."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=60)
    reporter: str | None = None
    probes: list[str] = Field(min_length=1)
    target_taxid: int | None = Field(
        default=None, gt=0, description="taxon this channel should detect (default: the target)"
    )
    taxa: list[TargetTaxon] = Field(
        default_factory=list,
        description="taxa inside this channel's target that are not its target (as target.taxa); "
        "default: target.taxa when the channel's target is the assay's",
    )


class Assay(BaseModel):
    """One real-time PCR assay: forward primer(s), reverse primer(s), probe(s), and its target.

    Each role takes one sequence (as before), one named oligo, or a list of named oligos. Oligos
    of the same role are alternatives in the same reaction mix (e.g. a second forward primer for a
    lineage a wobble base cannot bridge). Probes with the same reporter are alternatives; probes
    with different reporters detect different regions (channels).
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    assay_name: str = Field(min_length=1, max_length=120)
    forward: list[Oligo]
    reverse: list[Oligo]
    probe: list[Oligo]
    probe_reporter: str | None = Field(
        default=None, description="Default reporter for probes that do not name their own"
    )
    probe_quencher: str | None = Field(
        default=None, description="Default quencher for probes that do not name their own"
    )
    probe_modifications: list[str] = Field(
        default_factory=list, description="Default modifications for probes without their own"
    )
    template_type: TemplateType = TemplateType.DNA
    target: Target
    near_neighbour_taxids: list[int] = Field(default_factory=list)
    exclusion_taxids: list[int] = Field(default_factory=list)
    off_target_exclude: list[OffTargetExclusion] = Field(
        default_factory=list,
        description="taxa left out of every off-target search, each with a reason shown in "
        "the report (for records NCBI files under the wrong taxon)",
    )
    exclusivity_organisms: list[str] = Field(
        default_factory=list,
        description="This assay's own exclusivity panel (organism names, resolved to taxonomy "
        "IDs the same way as the global list). Used for the exclusivity tier when "
        "'organisms.source' is 'assay' (the default) and this list is non-empty; see "
        "config.yaml's 'organisms' section.",
    )
    reference_amplicon: str | None = Field(
        default=None,
        description="Optional reference amplicon (sense strand); the first of "
        "reference_amplicons when several are given.",
    )
    reference_amplicons: list[ReferenceAmplicon] = Field(
        default_factory=list,
        description="Optional named reference amplicons, one per lineage; each oligo is placed in "
        "the one it fits best.",
    )
    loci: list[Locus] = Field(
        default_factory=list,
        description="the amplified region(s); default: one, from every oligo of the mix",
    )
    channels: list[Channel] = Field(
        default_factory=list,
        description="the detection channels; default: one per reporter, with the target",
    )
    oligo_source: str | None = Field(default=None, description="Where the oligos come from")
    notes: str | None = None
    evidence: list[LabEvidence] = Field(
        default_factory=list,
        description="wet-lab results per oligo variant; they replace the in silico class",
    )
    settings: dict[str, Any] = Field(
        default_factory=dict,
        description="This assay's own settings, in config.yaml's structure, applied over the "
        "defaults and any --config file (sections: " + ", ".join(ASSAY_SETTING_SECTIONS) + ")",
    )

    @field_validator("settings", mode="before")
    @classmethod
    def _settings(cls, v: Any) -> dict[str, Any]:
        if v is None:
            return {}
        if not isinstance(v, dict):
            raise ValueError("settings must be a mapping, in the structure of config.yaml")
        # a section whose options are all commented out (as in the full template) reads as empty
        v = {k: val for k, val in v.items() if val is not None}
        for key, value in v.items():
            if key in ("ncbi", "report"):
                raise ValueError(
                    f"settings.{key} is lab-wide (servers, throttling, cache, report layout): "
                    "set it in a --config file, not per assay"
                )
            if key not in ASSAY_SETTING_SECTIONS:
                raise ValueError(
                    f"settings.{key} is not a configuration section; use one of "
                    + ", ".join(ASSAY_SETTING_SECTIONS)
                )
            if not isinstance(value, dict):
                raise ValueError(f"settings.{key} must be a mapping")
        return v

    @field_validator("forward", "reverse", "probe", mode="before")
    @classmethod
    def _oligos(cls, v: Any, info: Any) -> list[dict[str, Any]]:
        return _oligo_entries(info.field_name, v)

    @field_validator("reference_amplicon", mode="before")
    @classmethod
    def _amplicon(cls, v: Any) -> str | None:
        if v is None or (isinstance(v, str) and not v.strip()):
            return None
        return _clean_amplicon(v)

    @field_validator("probe_modifications", mode="before")
    @classmethod
    def _mods(cls, v: Any) -> list[str]:
        return _modification_list(v)

    @model_validator(mode="after")
    def _mix(self) -> Assay:
        """Unique names; probe defaults; one reference list (reference_amplicon = the first)."""
        seen: set[str] = set()
        for o in self.oligo_list:
            if not _NAME_RE.match(o.name) or _DEGENERATE_SUFFIX.search(o.name):
                raise ValueError(
                    f"oligo name '{o.name}': use letters, digits, '.', '_' or '-' (at most 40, "
                    "no spaces), not ending in '_v' + a number (reserved for degenerate variants)"
                )
            if o.name in seen:
                raise ValueError(f"oligo name '{o.name}' is used twice; names must be unique")
            seen.add(o.name)
        for e in self.evidence:
            if e.oligo not in seen:
                raise ValueError(
                    f"evidence: no oligo named '{e.oligo}' (oligos: {', '.join(sorted(seen))})"
                )
        for p in self.probe:
            p.reporter = p.reporter or self.probe_reporter
            p.quencher = p.quencher or self.probe_quencher
            p.modifications = p.modifications or list(self.probe_modifications)
        derived = bool(self.reference_amplicons) and (
            self.reference_amplicon == self.reference_amplicons[0].sequence
        )  # a saved assay carries both: the single field is the first of the list
        if self.reference_amplicon and self.reference_amplicons and not derived:
            raise ValueError("give either reference_amplicon or reference_amplicons, not both")
        if self.reference_amplicon and not derived:
            self.reference_amplicons = [
                ReferenceAmplicon(name="reference", sequence=self.reference_amplicon)
            ]
        elif self.reference_amplicons:
            names = [r.name for r in self.reference_amplicons]
            if len(set(names)) != len(names):
                raise ValueError("reference_amplicons names must be unique")
            self.reference_amplicon = self.reference_amplicons[0].sequence
        self._loci()
        self._channels()
        return self

    def _loci(self) -> None:
        """One locus from the whole mix, or check the given ones (names, roles, coverage)."""
        if not self.loci:
            self.loci = [
                Locus(
                    # a locus name holds 60 characters; the gene field is free text
                    name=(self.target.gene or "").strip()[:60].strip() or "target region",
                    primers=[o.name for o in [*self.forward, *self.reverse]],
                    probes=[o.name for o in self.probe],
                    references=list(self.reference_amplicons),
                    context_accession=self.target.accession,
                    scan_taxid=self.target.taxid,
                )
            ]
            return
        roles = {o.name: o.role for o in self.oligo_list}
        _unique("loci", [lc.name for lc in self.loci])
        probe_locus: dict[str, str] = {}
        used: set[str] = set()
        for lc in self.loci:
            for name in [*lc.primers, *lc.probes]:
                if name not in roles:
                    raise ValueError(f"locus '{lc.name}': no oligo named '{name}'")
            if {roles[n] for n in lc.primers} != {"forward", "reverse"}:
                raise ValueError(
                    f"locus '{lc.name}': list at least one forward and one reverse primer "
                    "under 'primers' (probes go under 'probes')"
                )
            if not lc.probes or any(roles[n] != "probe" for n in lc.probes):
                raise ValueError(f"locus '{lc.name}': 'probes' takes one or more probe names")
            for n in lc.probes:
                if n in probe_locus:
                    raise ValueError(
                        f"probe '{n}' is in loci '{probe_locus[n]}' and '{lc.name}'; a probe "
                        "binds inside one product"
                    )
                probe_locus[n] = lc.name
            used.update(lc.primers, lc.probes)
            if lc.scan_taxid is None:
                lc.scan_taxid = self.target.taxid
            if lc.context_accession is None:
                lc.context_accession = self.target.accession
        missing = [o.name for o in self.oligo_list if o.name not in used]
        if missing:
            raise ValueError(f"oligo(s) {', '.join(missing)} belong to no locus")
        first = self.loci[0].references
        if self.reference_amplicons and self.reference_amplicons != first:
            raise ValueError(
                "with 'loci', give the reference fragments per locus (loci: references), not in "
                "reference_amplicon(s)"
            )
        # the variant analysis still reads the first locus's fragments here (overhaul step 1)
        self.reference_amplicons = list(first)
        self.reference_amplicon = first[0].sequence if first else None

    def _channels(self) -> None:
        """One channel per reporter, or check the given ones (probes, reporters, targets)."""
        if not self.channels:
            groups: dict[str | None, list[str]] = {}
            for p in self.probe:
                groups.setdefault(p.reporter, []).append(p.name)
            self.channels = [
                Channel(name=rep or "probe", reporter=rep, probes=names,
                        target_taxid=self.target.taxid, taxa=list(self.target.taxa))
                for rep, names in groups.items()
            ]  # fmt: skip
            return
        _unique("channels", [c.name for c in self.channels])
        probes = {p.name: p for p in self.probe}
        seen: dict[str, str] = {}
        for ch in self.channels:
            for n in ch.probes:
                if n not in probes:
                    raise ValueError(f"channel '{ch.name}': no probe named '{n}'")
                if n in seen:
                    raise ValueError(f"probe '{n}' is in channels '{seen[n]}' and '{ch.name}'")
                seen[n] = ch.name
            own = {probes[n].reporter for n in ch.probes} - {None}
            if ch.reporter is None and len(own) > 1:
                raise ValueError(
                    f"channel '{ch.name}': its probes have different reporters "
                    f"({', '.join(sorted(own))}); one channel is one dye"
                )
            ch.reporter = ch.reporter or next(iter(own), None)
            if ch.reporter is not None and own - {ch.reporter}:
                raise ValueError(
                    f"channel '{ch.name}' reads {ch.reporter}, but probe(s) of it carry "
                    f"{', '.join(sorted(own - {ch.reporter}))}"
                )
            for n in ch.probes:
                probes[n].reporter = probes[n].reporter or ch.reporter
            if ch.target_taxid is None:
                ch.target_taxid = self.target.taxid
            if not ch.taxa and ch.target_taxid == self.target.taxid:
                ch.taxa = list(self.target.taxa)
            if ch.target_taxid in {x.taxid for x in ch.taxa}:
                raise ValueError(f"channel '{ch.name}': 'taxa' must not contain its own target")
        missing = [n for n in probes if n not in seen]
        if missing:
            raise ValueError(f"probe(s) {', '.join(missing)} belong to no channel")
        dyes = [c.reporter for c in self.channels if c.reporter is not None]
        if len(set(dyes)) != len(dyes):
            raise ValueError("two channels read the same reporter dye; merge them into one")

    def channel_of(self, probe: str) -> Channel:
        """The channel a probe is read in."""
        return next(c for c in self.channels if probe in c.probes)

    def locus_of(self, oligo: str) -> list[Locus]:
        """The loci an oligo belongs to (a primer may serve several)."""
        return [lc for lc in self.loci if oligo in (*lc.primers, *lc.probes)]

    @field_validator("near_neighbour_taxids", "exclusion_taxids")
    @classmethod
    def _taxids(cls, v: list[int]) -> list[int]:
        if any(t <= 0 for t in v):
            raise ValueError("taxonomy IDs must be positive integers")
        return sorted(set(v))

    @field_validator("exclusivity_organisms")
    @classmethod
    def _exclusivity_organisms(cls, v: list[str]) -> list[str]:
        seen: dict[str, None] = {}
        for name in v:
            name = name.strip()
            if not name:
                raise ValueError("exclusivity_organisms entries must not be empty")
            seen.setdefault(name, None)
        return list(seen)

    @property
    def oligo_list(self) -> list[Oligo]:
        """Every oligo of the mix, forward first, then reverse, then probe."""
        return [*self.forward, *self.reverse, *self.probe]

    @property
    def amplicon_list(self) -> list[Oligo]:
        """Every oligo in its order on the amplicon: forward, probe, reverse. The report and the
        workbook list oligos this way, as the whole-fragment table reads (user, 2026-11-20); the
        searches keep :attr:`oligo_list`, so a report change cannot alter what is searched."""
        return [*self.forward, *self.probe, *self.reverse]

    @property
    def oligos(self) -> dict[str, str]:
        """Sequence by oligo name, in report order (name = role for a single unnamed oligo)."""
        return {o.name: o.sequence for o in self.oligo_list}

    def by_role(self, role: str) -> list[Oligo]:
        return {"forward": self.forward, "reverse": self.reverse, "probe": self.probe}[role]

    def oligo(self, name: str) -> Oligo:
        return next(o for o in self.oligo_list if o.name == name)

    def graded(self, site: Any) -> Any:
        """A target-tier SiteResult with its graded mismatch class (docs/MISMATCH_CLASSES.md)."""
        from .oligo.grade import grade_fields, lab_fields

        name = _DEGENERATE_SUFFIX.sub("", site.query)
        o = next((x for x in self.oligo_list if x.name == name), None)
        mgb = o is not None and o.has_mgb()
        fields = grade_fields(site.q_aln, site.s_aln, site.role, mgb=mgb)
        lab = self.evidence_for(name, site.q_aln, site.s_aln)
        if lab is not None:
            fields = lab_fields(lab, fields)
        return site.model_copy(update=fields)

    def evidence_for(self, oligo: str, q_aln: str, s_aln: str) -> LabEvidence | None:
        """The lab result recorded for this oligo and site variant, if any."""
        if not self.evidence:
            return None
        from .oligo.grade import site_string

        key = site_string(q_aln, s_aln)
        return next((e for e in self.evidence if e.oligo == oligo and e.variant == key), None)

    def role_of(self, label: str) -> str:
        """Role of an oligo name or query label (``NG-P1`` or a degenerate ``NG-P1_v2``)."""
        name = _DEGENERATE_SUFFIX.sub("", label)
        for o in self.oligo_list:
            if o.name in (label, name):
                return o.role
        raise KeyError(f"no oligo named '{label}' in the assay")

    @property
    def multi_oligo(self) -> bool:
        """More than one oligo for some role."""
        return any(len(self.by_role(r)) > 1 for r in ROLES)

    @property
    def slug(self) -> str:
        """Filesystem-safe identifier derived from the assay name."""
        return re.sub(r"[^A-Za-z0-9._-]+", "-", self.assay_name).strip("-.").lower() or "assay"

    def declared_modifications(self, unreliable_tokens: Iterable[str]) -> list[str]:
        """Modifications that make nearest-neighbour Tm unreliable, over every probe."""
        found: dict[str, None] = {}
        for p in self.probe:
            found.update(dict.fromkeys(p.declared_modifications(unreliable_tokens)))
        return list(found)
