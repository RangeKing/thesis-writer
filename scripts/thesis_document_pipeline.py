#!/usr/bin/env python3
"""Compile and audit a document-level Chinese thesis package.

Drafting uses stable citation keys such as ``{{cite:raissi2019,wang2022}}``.
Only after the final section order is known does this module deduplicate sources,
assign numeric citations (when configured), normalize terminology, and run hard
and soft checks.  The JSON package is intentionally explicit: provenance and
claim-to-evidence decisions that cannot be inferred safely must be recorded by
the writer or confirmed by the author.
"""

from __future__ import annotations

import argparse
import copy
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from thesis_surface_gate import find_surface_traces


CITATION_MARKER_RE = re.compile(r"\{\{cite:([^{}]+)\}\}")
LEGACY_NUMERIC_RE = re.compile(r"\[(?:\d+)(?:\s*[-–—,，]\s*\d+)*\]")
AUTHOR_YEAR_RE = re.compile(
    r"[（(][^（）()\n]{0,60}(?:19|20)\d{2}[a-z]?[^（）()\n]{0,20}[）)]"
)
ABBREVIATION_RE = re.compile(
    r"(?<![A-Za-z0-9])([A-Z]{2,}(?:[-–—][A-Z0-9]+)*(?:s)?)(?![A-Za-z0-9])"
)
THESIS_LINK_RE = re.compile(
    r"(?:为(?:本文|本研究|本论文)(?:的)?(?:研究)?(?:提供|奠定)|"
    r"(?:本文|本研究|本论文)(?:据此|基于|将|拟|针对|开展|采用|构建|研究))"
)

SOURCE_CLASSES = {
    "external_academic",
    "author_paper",
    "author_prior_work",
    "internal_unpublished",
    "current_thesis_draft",
    "school_rule",
    "data_code_record",
    "unknown",
}

RESEARCH_ORDINARY_FUNCTIONS = {
    "representative_studies",
    "object_classification",
    "method_comparison",
    "temporal_development",
    "scale_comparison",
    "data_condition_comparison",
    "consensus",
    "controversy",
    "limitation_analysis",
    "unresolved_question",
}
RESEARCH_SYNTHESIS_FUNCTIONS = {
    "synthesis",
    "synthesis_existing_gap",
    "synthesis_existing",
    "synthesis_gap",
    "synthesis_entry",
}
MULTI_EVIDENCE_CLAIM_TYPES = {
    "consensus",
    "controversy",
    "comparison",
    "development",
    "replication",
    "heterogeneous_conditions",
    "systematic_review",
    "meta_analysis",
}
DIRECT_EVIDENCE_CLAIM_TYPES = {
    "data",
    "causal",
    "method_performance",
    "research_gap",
    "controversy",
}
DEFAULT_EXEMPT_ABBREVIATIONS = {
    "SI",
    "DOI",
    "ORCID",
}


@dataclass(frozen=True)
class Issue:
    code: str
    message: str
    location: str
    action: str

    def as_dict(self) -> dict[str, str]:
        return {
            "code": self.code,
            "message": self.message,
            "location": self.location,
            "action": self.action,
        }


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def normalize_identifier(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]", "", value)


def normalize_title(value: str) -> str:
    return normalize_identifier(value)


def normalize_doi(value: str | None) -> str:
    if not value:
        return ""
    cleaned = value.strip().casefold()
    cleaned = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", cleaned)
    cleaned = re.sub(r"^doi\s*:\s*", "", cleaned)
    return cleaned.rstrip(". ")


def normalize_name(value: str) -> str:
    return normalize_identifier(value)


def first_author(reference: dict[str, Any]) -> str:
    authors = reference.get("authors") or []
    return normalize_name(str(authors[0])) if authors else ""


def issue(
    target: list[Issue], code: str, message: str, location: str, action: str
) -> None:
    target.append(Issue(code, message, location, action))


def all_paragraphs(document: dict[str, Any]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    result: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for section in document.get("sections", []):
        for paragraph in section.get("paragraphs", []):
            result.append((section, paragraph))
    return result


def paragraph_location(section: dict[str, Any], paragraph: dict[str, Any]) -> str:
    return f"{section.get('id', '?')}/{paragraph.get('id', '?')}"


def audit_output_surfaces(
    package: dict[str, Any], hard_errors: list[Issue]
) -> dict[str, Any]:
    hits: list[dict[str, str]] = []
    misplaced: list[dict[str, str]] = []
    for section, paragraph in all_paragraphs(package):
        location = paragraph_location(section, paragraph)
        delivery_surface = str(paragraph.get("delivery_surface", "manuscript"))
        if delivery_surface != "manuscript":
            misplaced.append({"location": location, "delivery_surface": delivery_surface})
            issue(
                hard_errors,
                "NONMANUSCRIPT_SURFACE_IN_DOCUMENT_PACKAGE",
                f"Paragraph is labelled {delivery_surface!r} but remains in the manuscript package.",
                location,
                "Move user feedback/internal-register content outside the manuscript package before compilation.",
            )
            continue
        for hit in find_surface_traces(str(paragraph.get("text", ""))):
            located = {**hit, "location": location}
            hits.append(located)
            issue(
                hard_errors,
                "THESIS_SURFACE_LEAK",
                f"Thesis-facing text contains {hit['code']}: {hit['match']}",
                location,
                (
                    "Remove the process/feedback narration from the manuscript and route it to "
                    "user feedback or the internal register. Draft a separate scientific limitation "
                    "only if the chapter genuinely requires one."
                ),
            )
    return {
        "status": "blocked" if hits or misplaced else "pass",
        "severity": "T0" if hits or misplaced else None,
        "hit_count": len(hits),
        "hits": hits,
        "misplaced_nonmanuscript_paragraphs": misplaced,
    }


def detect_citation_style(
    package: dict[str, Any], hard_errors: list[Issue]
) -> str | None:
    configured = package.get("citation_style") or package.get("school_rules", {}).get(
        "citation_style"
    )
    if configured in {"numeric", "author_year"}:
        return configured
    if configured not in {None, "", "auto"}:
        issue(
            hard_errors,
            "UNSUPPORTED_CITATION_STYLE",
            f"Unsupported citation style: {configured}",
            "document",
            "Use numeric or author_year according to the school template.",
        )
        return None

    body = "\n".join(
        str(paragraph.get("text", ""))
        for _, paragraph in all_paragraphs(package)
    )
    numeric_hits = len(LEGACY_NUMERIC_RE.findall(body))
    author_year_hits = len(AUTHOR_YEAR_RE.findall(body))
    if numeric_hits and author_year_hits:
        issue(
            hard_errors,
            "MIXED_CITATION_STYLE",
            "Both numeric and author-year citations were detected.",
            "document",
            "Resolve the school-required style before compilation; do not mix styles.",
        )
        return None
    if numeric_hits:
        return "numeric"
    if author_year_hits:
        return "author_year"
    issue(
        hard_errors,
        "CITATION_STYLE_UNRESOLVED",
        "No school rule or existing citation style could be identified.",
        "document",
        "Record the school/user citation style instead of guessing.",
    )
    return None


def references_by_key(
    package: dict[str, Any], hard_errors: list[Issue]
) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(package.get("references", []), start=1):
        reference = copy.deepcopy(raw)
        key = str(reference.get("key", "")).strip()
        if not key:
            issue(
                hard_errors,
                "REFERENCE_KEY_MISSING",
                "A reference has no stable key.",
                f"references[{index}]",
                "Assign a DOI/database/canonical citation key before drafting.",
            )
            continue
        if key in result:
            issue(
                hard_errors,
                "REFERENCE_KEY_DUPLICATE",
                f"Stable key {key!r} occurs more than once.",
                f"references[{index}]",
                "Keep one record per input key; deduplication happens across distinct keys.",
            )
            continue
        result[key] = reference
    return result


def deduplicate_references(
    references: dict[str, dict[str, Any]], warnings: list[Issue]
) -> tuple[dict[str, str], dict[str, dict[str, Any]], list[dict[str, Any]]]:
    key_to_canonical: dict[str, str] = {}
    canonical: dict[str, dict[str, Any]] = {}
    duplicate_groups: list[dict[str, Any]] = []
    group_members: dict[str, list[str]] = defaultdict(list)

    doi_owner: dict[str, str] = {}
    signature_owner: dict[tuple[str, str, str], str] = {}

    for key, reference in references.items():
        doi = normalize_doi(reference.get("doi"))
        title = normalize_title(str(reference.get("title", "")))
        author = first_author(reference)
        year = str(reference.get("year", "")).strip()
        owner: str | None = None
        reason = ""
        if doi and doi in doi_owner:
            owner = doi_owner[doi]
            reason = "same DOI"
        elif title and author and year and (title, author, year) in signature_owner:
            owner = signature_owner[(title, author, year)]
            reason = "same normalized title, first author, and year"
        elif title and author and year:
            for candidate_key, candidate in canonical.items():
                candidate_title = normalize_title(str(candidate.get("title", "")))
                if not candidate_title or first_author(candidate) != author:
                    continue
                if str(candidate.get("year", "")).strip() != year:
                    continue
                similarity = difflib.SequenceMatcher(None, title, candidate_title).ratio()
                if similarity >= 0.94:
                    owner = candidate_key
                    reason = f"title variant similarity {similarity:.3f} with same author/year"
                    break

        if owner is None:
            owner = key
            canonical[key] = copy.deepcopy(reference)
            if doi:
                doi_owner[doi] = owner
            if title and author and year:
                signature_owner[(title, author, year)] = owner
        else:
            existing = canonical[owner]
            for field, value in reference.items():
                if field == "key" or value in (None, "", []):
                    continue
                if existing.get(field) in (None, "", []):
                    existing[field] = copy.deepcopy(value)
            group_members[owner].append(key)
            group_members[owner].append(f"__reason__:{reason}")
        key_to_canonical[key] = owner

    for owner, values in group_members.items():
        members = [owner] + [value for value in values if not value.startswith("__reason__:")]
        reasons = [value.split(":", 1)[1] for value in values if value.startswith("__reason__:")]
        duplicate_groups.append(
            {"canonical_key": owner, "merged_keys": list(dict.fromkeys(members)), "reasons": reasons}
        )

    keys = list(canonical)
    for left_index, left_key in enumerate(keys):
        left = canonical[left_key]
        left_title = normalize_title(str(left.get("title", "")))
        if not left_title:
            continue
        for right_key in keys[left_index + 1 :]:
            right = canonical[right_key]
            right_title = normalize_title(str(right.get("title", "")))
            if not right_title:
                continue
            similarity = difflib.SequenceMatcher(None, left_title, right_title).ratio()
            if similarity >= 0.90 and (
                first_author(left) != first_author(right)
                or str(left.get("year", "")) != str(right.get("year", ""))
            ):
                issue(
                    warnings,
                    "POSSIBLE_REFERENCE_COLLISION",
                    f"{left_key} and {right_key} have very similar titles but different author/year metadata.",
                    "references",
                    "Do not merge automatically; ask the author to confirm whether these are distinct works.",
                )
    return key_to_canonical, canonical, duplicate_groups


def citation_keys_from(text: str) -> list[str]:
    keys: list[str] = []
    for match in CITATION_MARKER_RE.finditer(text):
        keys.extend(item.strip() for item in match.group(1).split(",") if item.strip())
    return keys


def compress_numbers(numbers: Iterable[int], minimum_run: int) -> str:
    ordered = sorted(set(numbers))
    groups: list[str] = []
    start = previous = None
    for number in ordered + [None]:  # type: ignore[list-item]
        if start is None:
            start = previous = number
            continue
        if number is not None and previous is not None and number == previous + 1:
            previous = number
            continue
        assert previous is not None
        run_length = previous - start + 1  # type: ignore[operator]
        if run_length >= minimum_run:
            groups.append(f"{start}-{previous}")
        else:
            groups.extend(str(value) for value in range(start, previous + 1))  # type: ignore[arg-type]
        start = previous = number
    return ",".join(groups)


def author_year_label(reference: dict[str, Any]) -> str:
    explicit = str(reference.get("citation_label", "")).strip()
    if explicit:
        return explicit
    authors = [str(value).strip() for value in reference.get("authors", []) if str(value).strip()]
    year = str(reference.get("year", "n.d.")).strip()
    if not authors:
        return f"[作者待核验]，{year}"
    if len(authors) == 1:
        author = authors[0]
    elif re.search(r"[\u4e00-\u9fff]", authors[0]):
        author = f"{authors[0]}等"
    else:
        author = f"{authors[0].split(',')[0]} et al."
    return f"{author}，{year}"


def author_identity_matches(
    package: dict[str, Any], references: dict[str, dict[str, Any]]
) -> dict[str, list[str]]:
    identity = package.get("author_identity", {})
    names = {normalize_name(str(value)) for value in identity.get("names", []) if value}
    names.update(normalize_name(str(value)) for value in identity.get("name_variants", []) if value)
    orcids = {normalize_identifier(str(value)) for value in identity.get("orcids", []) if value}
    emails = {
        normalize_space(str(value)).casefold()
        for value in identity.get("emails", [])
        if value
    }
    marked = {str(value) for value in identity.get("marked_reference_keys", [])}
    titles = {normalize_title(str(value)) for value in identity.get("paper_titles", []) if value}
    coauthor_sets = [
        {normalize_name(str(name)) for name in group if name}
        for group in identity.get("coauthor_sets", [])
    ]
    matches: dict[str, list[str]] = {}
    for key, reference in references.items():
        reasons: list[str] = []
        reference_authors = {
            normalize_name(str(value)) for value in reference.get("authors", []) if value
        }
        corresponding_authors = {
            normalize_name(str(value))
            for field in ("corresponding_authors", "corresponding_author_names")
            for value in reference.get(field, [])
            if value
        }
        reference_authors.update(corresponding_authors)
        reference_orcids = {
            normalize_identifier(str(value)) for value in reference.get("orcids", []) if value
        }
        reference_emails = {
            normalize_space(str(value)).casefold()
            for value in reference.get("corresponding_author_emails", [])
            if value
        }
        if key in marked:
            reasons.append("explicitly marked author work")
        if names & reference_authors:
            reasons.append("author name or supplied name variant matched")
        if orcids & reference_orcids:
            reasons.append("ORCID matched")
        if names & corresponding_authors:
            reasons.append("corresponding author name matched")
        if emails & reference_emails:
            reasons.append("corresponding author email matched")
        if normalize_title(str(reference.get("title", ""))) in titles and titles:
            reasons.append("author paper title matched")
        if any(group and group.issubset(reference_authors) for group in coauthor_sets):
            reasons.append("supplied coauthor combination matched")
        if reasons:
            matches[key] = reasons
    return matches


def audit_sources_and_research_status(
    package: dict[str, Any],
    references: dict[str, dict[str, Any]],
    key_to_canonical: dict[str, str],
    hard_errors: list[Issue],
    warnings: list[Issue],
) -> dict[str, Any]:
    sources: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(package.get("sources", []), start=1):
        source_id = str(raw.get("id", "")).strip()
        source_class = str(raw.get("source_class", "unknown"))
        if not source_id:
            issue(
                hard_errors,
                "SOURCE_ID_MISSING",
                "A source record has no stable material ID.",
                f"sources[{index}]",
                "Assign a stable source ID before drafting.",
            )
            continue
        if source_class not in SOURCE_CLASSES:
            issue(
                hard_errors,
                "SOURCE_CLASS_INVALID",
                f"Unknown source class {source_class!r}.",
                source_id,
                "Use one of the documented source classes.",
            )
        sources[source_id] = raw

    author_matches = author_identity_matches(package, references)
    canonical_author_matches: dict[str, list[str]] = defaultdict(list)
    for key, reasons in author_matches.items():
        canonical_author_matches[key_to_canonical.get(key, key)].extend(reasons)

    sources_by_reference: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for source in sources.values():
        reference_key = str(source.get("reference_key", ""))
        if reference_key:
            sources_by_reference[key_to_canonical.get(reference_key, reference_key)].append(source)

    for source_id, source in sources.items():
        reference_key = str(source.get("reference_key", ""))
        canonical_key = key_to_canonical.get(reference_key, reference_key)
        if canonical_key in canonical_author_matches and source.get("source_class") == "external_academic":
            issue(
                hard_errors,
                "AUTHORSHIP_CLASS_CONFLICT",
                f"{source_id} is labelled external but matches the thesis author.",
                source_id,
                "Reclassify it as author_paper/author_prior_work and keep it out of research status.",
            )

    research_sections: list[dict[str, Any]] = []
    for section in package.get("sections", []):
        if section.get("kind") != "research_status":
            continue
        research_sections.append(section)
        paragraphs = section.get("paragraphs", [])
        synthesis_indexes: list[int] = []
        synthesis_components: set[str] = set()
        for index, paragraph in enumerate(paragraphs):
            location = paragraph_location(section, paragraph)
            function = str(paragraph.get("function", ""))
            if function in RESEARCH_SYNTHESIS_FUNCTIONS:
                synthesis_indexes.append(index)
                synthesis_components.update(paragraph.get("synthesis_components", []))
            elif function not in RESEARCH_ORDINARY_FUNCTIONS:
                issue(
                    warnings,
                    "RESEARCH_PARAGRAPH_FUNCTION_UNCLEAR",
                    f"Paragraph function {function!r} does not identify its review job.",
                    location,
                    "Assign an object/method/time/scale/consensus/controversy/limitation function before prose generation.",
                )
            if function in RESEARCH_ORDINARY_FUNCTIONS and THESIS_LINK_RE.search(
                str(paragraph.get("text", ""))
            ):
                issue(
                    hard_errors,
                    "PREMATURE_THESIS_LINK",
                    "An ordinary research-status paragraph links existing studies to the current thesis.",
                    location,
                    "Remove the thesis link; state it once in the final synthesis/entry paragraph.",
                )

            for source_id in paragraph.get("source_ids", []):
                source = sources.get(str(source_id))
                if source is None:
                    issue(
                        hard_errors,
                        "SOURCE_UNREGISTERED",
                        f"Paragraph uses unregistered source {source_id!r}.",
                        location,
                        "Register and classify the source before using it.",
                    )
                    continue
                source_class = source.get("source_class", "unknown")
                if source_class == "unknown":
                    issue(
                        hard_errors,
                        "RESEARCH_STATUS_UNKNOWN_SOURCE",
                        f"Source {source_id} has unknown authorship/provenance.",
                        location,
                        "Mark it for author confirmation; do not assume it is external research.",
                    )
                elif source_class != "external_academic":
                    issue(
                        hard_errors,
                        "AUTHOR_WORK_IN_RESEARCH_STATUS",
                        f"Research status uses {source_id} classified as {source_class}.",
                        location,
                        "Remove it and transfer defensible content to prior-work/method/results/thesis-work sections.",
                    )
                reference_key = str(source.get("reference_key", ""))
                canonical_key = key_to_canonical.get(reference_key, reference_key)
                if canonical_key in canonical_author_matches:
                    issue(
                        hard_errors,
                        "AUTHOR_MATCH_IN_RESEARCH_STATUS",
                        f"Research status cites author-matched reference {reference_key}.",
                        location,
                        "Keep published author papers out of domestic/foreign research status.",
                    )

            for raw_key in citation_keys_from(str(paragraph.get("text", ""))):
                canonical_key = key_to_canonical.get(raw_key, raw_key)
                linked_sources = sources_by_reference.get(canonical_key, [])
                if not linked_sources:
                    issue(
                        hard_errors,
                        "RESEARCH_STATUS_CITATION_UNCLASSIFIED",
                        f"Research status cites {raw_key} without a classified source record.",
                        location,
                        "Classify its material source and authorship before treating it as external research.",
                    )
                    continue
                for linked_source in linked_sources:
                    source_class = str(linked_source.get("source_class", "unknown"))
                    if source_class != "external_academic":
                        issue(
                            hard_errors,
                            "NONEXTERNAL_CITATION_IN_RESEARCH_STATUS",
                            f"Research status cites {raw_key} through a {source_class} source.",
                            location,
                            "Remove the citation/content from research status and transfer it to the proper author-work or thesis-work section.",
                        )
                if canonical_key in canonical_author_matches:
                    issue(
                        hard_errors,
                        "AUTHOR_MATCH_CITATION_IN_RESEARCH_STATUS",
                        f"Research status cites author-matched work {raw_key}.",
                        location,
                        "Published status does not make author work external; remove it from this section.",
                    )

            paragraph_fingerprint = normalize_identifier(str(paragraph.get("text", "")))
            for source_id, source in sources.items():
                if source.get("source_class") == "external_academic":
                    continue
                for snippet in source.get("content_snippets", []):
                    snippet_fingerprint = normalize_identifier(str(snippet))
                    if min(len(paragraph_fingerprint), len(snippet_fingerprint)) < 20:
                        continue
                    contained = (
                        snippet_fingerprint in paragraph_fingerprint
                        or paragraph_fingerprint in snippet_fingerprint
                    )
                    similarity = difflib.SequenceMatcher(
                        None, paragraph_fingerprint, snippet_fingerprint
                    ).ratio()
                    if contained or similarity >= 0.82:
                        issue(
                            hard_errors,
                            "NONEXTERNAL_TEXT_REUSE_IN_RESEARCH_STATUS",
                            f"Research-status text overlaps material from {source_id} ({source.get('source_class')}).",
                            location,
                            "Remove the paraphrased/reused author or internal material; rebuild the claim from verified external literature.",
                        )
                for fact in source.get("distinctive_facts", []):
                    fact_fingerprint = normalize_identifier(str(fact))
                    if len(fact_fingerprint) >= 6 and fact_fingerprint in paragraph_fingerprint:
                        issue(
                            hard_errors,
                            "NONEXTERNAL_RESULT_FINGERPRINT_IN_RESEARCH_STATUS",
                            f"Research status contains a distinctive fact registered to {source_id}.",
                            location,
                            "Remove the author/internal result and verify that the resulting gap remains supported by external evidence.",
                        )

        if paragraphs:
            earliest_allowed = max(0, len(paragraphs) - 2)
            if any(index < earliest_allowed for index in synthesis_indexes):
                issue(
                    hard_errors,
                    "RESEARCH_SYNTHESIS_TOO_EARLY",
                    "Existing-results/gap/thesis-entry synthesis appears before the final one or two paragraphs.",
                    str(section.get("id", "?")),
                    "Keep ordinary review paragraphs focused on literature relationships; synthesize at the end.",
                )
            missing = {"existing", "gap", "entry"} - synthesis_components
            if missing:
                issue(
                    hard_errors,
                    "RESEARCH_SYNTHESIS_INCOMPLETE",
                    f"Final research-status synthesis lacks: {', '.join(sorted(missing))}.",
                    str(section.get("id", "?")),
                    "End with explicit existing achievements, evidence-backed gaps, and the matched thesis entry point.",
                )

    return {
        "source_count": len(sources),
        "author_matches": dict(canonical_author_matches),
        "research_status_sections": [section.get("id") for section in research_sections],
    }


def audit_claim_evidence(
    package: dict[str, Any],
    key_to_canonical: dict[str, str],
    hard_errors: list[Issue],
    warnings: list[Issue],
) -> dict[str, Any]:
    sources = {str(item.get("id")): item for item in package.get("sources", [])}
    claims = {str(item.get("id")): item for item in package.get("claims", [])}
    mapped_claims: set[str] = set()
    for section, paragraph in all_paragraphs(package):
        location = paragraph_location(section, paragraph)
        paragraph_citations = {
            key_to_canonical.get(key, key) for key in citation_keys_from(str(paragraph.get("text", "")))
        }
        paragraph_claims = [str(value) for value in paragraph.get("claim_ids", [])]
        for claim_id in paragraph_claims:
            claim = claims.get(claim_id)
            if claim is None:
                issue(
                    hard_errors,
                    "CLAIM_UNREGISTERED",
                    f"Paragraph refers to unknown claim {claim_id!r}.",
                    location,
                    "Register the verifiable claim and its evidence before drafting.",
                )
                continue
            mapped_claims.add(claim_id)
            claim_type = str(claim.get("type", "background"))
            evidence = claim.get("evidence", [])
            requires_evidence = bool(
                claim.get(
                    "requires_evidence",
                    claim_type not in {"common_knowledge", "current_work_description"},
                )
            )
            if requires_evidence and not evidence:
                issue(
                    hard_errors,
                    "CLAIM_WITHOUT_EVIDENCE",
                    f"Claim {claim_id} requires evidence but has none.",
                    location,
                    "Attach a direct/review/indirect/background source or soften/remove the claim.",
                )
            evidence_canonical_keys: set[str] = set()
            relations: set[str] = set()
            for item in evidence:
                source_id = str(item.get("source_id", ""))
                source = sources.get(source_id)
                if source is None:
                    issue(
                        hard_errors,
                        "CLAIM_EVIDENCE_SOURCE_MISSING",
                        f"Claim {claim_id} uses unknown source {source_id!r}.",
                        location,
                        "Register and classify the evidence source.",
                    )
                    continue
                if section.get("kind") == "research_status" and source.get(
                    "source_class"
                ) != "external_academic":
                    issue(
                        hard_errors,
                        "NONEXTERNAL_EVIDENCE_IN_RESEARCH_STATUS",
                        f"Claim {claim_id} relies on {source_id} classified as {source.get('source_class', 'unknown')}.",
                        location,
                        "Rebuild the review claim and any resulting research gap from external academic evidence only.",
                    )
                relation = str(item.get("relation", ""))
                relations.add(relation)
                if relation not in {"direct", "indirect", "review", "background", "contrary"}:
                    issue(
                        hard_errors,
                        "EVIDENCE_RELATION_MISSING",
                        f"Claim {claim_id} does not state how source {source_id} supports it.",
                        location,
                        "Record direct/indirect/review/background/contrary and a claim-specific support note.",
                    )
                if not normalize_space(str(item.get("supports", ""))):
                    issue(
                        hard_errors,
                        "EVIDENCE_SUPPORT_NOTE_MISSING",
                        f"Claim {claim_id} has no source-specific support explanation for {source_id}.",
                        location,
                        "State the exact proposition, data, comparison, or limitation supplied by this source.",
                    )
                reference_key = str(source.get("reference_key", ""))
                if reference_key:
                    evidence_canonical_keys.add(key_to_canonical.get(reference_key, reference_key))
            missing_local = evidence_canonical_keys - paragraph_citations
            if missing_local and section.get("kind") != "prior_work":
                issue(
                    hard_errors,
                    "CLAIM_EVIDENCE_NOT_CITED",
                    f"Claim {claim_id} maps to references not cited nearby: {sorted(missing_local)}.",
                    location,
                    "Place each citation in the sentence that states the supported claim.",
                )
            if claim_type in DIRECT_EVIDENCE_CLAIM_TYPES and evidence and not (
                {"direct", "review", "contrary"} & relations
            ):
                issue(
                    hard_errors,
                    "KEY_CLAIM_LACKS_DIRECT_EVIDENCE",
                    f"Claim {claim_id} relies only on indirect/background evidence.",
                    location,
                    "Use direct evidence or explicitly narrow the proposition.",
                )
            if claim_type in {"definition", "common_knowledge", "basic_fact"} and len(evidence) >= 3:
                issue(
                    warnings,
                    "BASIC_CLAIM_DENSE_CITATIONS",
                    f"A low-complexity {claim_type} claim carries {len(evidence)} sources.",
                    location,
                    "Keep only the most authoritative standard, foundational source, or high-quality review unless the sentence performs a real comparison.",
                )
            if len(evidence) >= 4 and claim_type not in MULTI_EVIDENCE_CLAIM_TYPES:
                issue(
                    warnings,
                    "CITATION_DENSITY_EXCEEDS_CLAIM_NEED",
                    f"Claim {claim_id} uses {len(evidence)} sources without a consensus/controversy/comparison function.",
                    location,
                    "Split distinct propositions or retain only the sources that directly carry this claim.",
                )

        if len(paragraph_claims) > 1 and paragraph.get("citation_placement") == "paragraph_end":
            issue(
                warnings,
                "AMBIGUOUS_PARAGRAPH_END_CITATIONS",
                "Several distinct claims share a paragraph-end citation bundle.",
                location,
                "Move each source next to the sentence it supports so the evidence responsibility is unambiguous.",
            )

    unused_claims = sorted(set(claims) - mapped_claims)
    return {
        "claim_count": len(claims),
        "claims_used_in_paragraphs": len(mapped_claims),
        "unmapped_claim_ids": unused_claims,
    }


def canonical_term_definition(term: dict[str, Any], partition: str, policy: dict[str, Any]) -> str:
    abbr = str(term.get("abbr", ""))
    english = str(term.get("en", ""))
    chinese = str(term.get("zh", ""))
    partition_policy = policy.get("partitions", {}).get(partition, {})
    format_name = partition_policy.get(
        "format", "en_abbr" if partition == "en_abstract" else "zh_en_abbr"
    )
    if format_name == "en_abbr":
        return f"{english} ({abbr})"
    return f"{chinese}（{english}，{abbr}）"


def replace_term_forms(text: str, term: dict[str, Any], replacement: str) -> str:
    forms = {
        str(term.get("abbr", "")),
        str(term.get("zh", "")),
        str(term.get("en", "")),
    }
    forms.update(str(value) for value in term.get("aliases", []) if value)
    abbr = str(term.get("abbr", ""))
    if "-" in abbr or "–" in abbr or "—" in abbr:
        forms.update(
            {
                abbr.replace("-", "–").replace("—", "–"),
                abbr.replace("–", "-").replace("—", "-"),
                abbr.replace("-", "—").replace("–", "—"),
            }
        )
    forms.discard("")
    for form in sorted(forms, key=len, reverse=True):
        if re.fullmatch(r"[A-Za-z0-9–—-]+", form):
            text = re.sub(
                rf"(?<![A-Za-z0-9–—-]){re.escape(form)}(?![A-Za-z0-9–—-])",
                replacement,
                text,
                flags=re.IGNORECASE,
            )
        else:
            text = text.replace(form, replacement)
    return text


def flexible_literal(value: str) -> str:
    """Escape literal text while tolerating harmless spacing variation."""

    return re.escape(normalize_space(value)).replace(r"\ ", r"\s+")


def collapse_existing_term_definitions(
    text: str, term: dict[str, Any], replacement: str
) -> str:
    """Collapse repeated Chinese/English definitions before global first-use repair."""

    chinese = normalize_space(str(term.get("zh", "")))
    english = normalize_space(str(term.get("en", "")))
    forms = {str(term.get("abbr", ""))}
    forms.update(str(value) for value in term.get("aliases", []) if value)
    abbr = str(term.get("abbr", ""))
    if "-" in abbr or "–" in abbr or "—" in abbr:
        forms.update(
            {
                abbr.replace("-", "–").replace("—", "–"),
                abbr.replace("–", "-").replace("—", "-"),
                abbr.replace("-", "—").replace("–", "—"),
            }
        )
    forms.discard("")
    if not forms:
        return text
    abbr_pattern = "(?:" + "|".join(
        re.escape(value) for value in sorted(forms, key=len, reverse=True)
    ) + ")"
    flags = re.IGNORECASE
    if chinese and english:
        text = re.sub(
            rf"{flexible_literal(chinese)}\s*[（(]\s*{flexible_literal(english)}\s*[,，]\s*{abbr_pattern}\s*[）)]",
            replacement,
            text,
            flags=flags,
        )
    if english:
        text = re.sub(
            rf"{flexible_literal(english)}\s*[（(]\s*{abbr_pattern}\s*[）)]",
            replacement,
            text,
            flags=flags,
        )
    return text


def term_form_present(text: str, term: dict[str, Any]) -> bool:
    forms = {
        str(term.get("abbr", "")),
        str(term.get("zh", "")),
        str(term.get("en", "")),
    }
    forms.update(str(value) for value in term.get("aliases", []) if value)
    forms.discard("")
    for form in forms:
        if re.fullmatch(r"[A-Za-z0-9–—-]+", form):
            if re.search(
                rf"(?<![A-Za-z0-9–—-]){re.escape(form)}(?![A-Za-z0-9–—-])",
                text,
                flags=re.IGNORECASE,
            ):
                return True
        elif form in text:
            return True
    return False


def term_replacement_priority(term: dict[str, Any]) -> int:
    """Prefer compound/full forms before shorter terms that they contain."""

    forms = {
        str(term.get("abbr", "")),
        str(term.get("zh", "")),
        str(term.get("en", "")),
    }
    forms.update(str(value) for value in term.get("aliases", []) if value)
    return max((len(value) for value in forms), default=0)


def normalize_chinese_term_spacing(text: str) -> str:
    """Remove draft-time spaces around terms in Chinese prose, not English prose."""

    cjk_or_punctuation = r"\u3400-\u9fff，。；：、！？（）"
    text = re.sub(
        rf"(?<=[{cjk_or_punctuation}])[ \t]+(?=[{cjk_or_punctuation}A-Za-z0-9])",
        "",
        text,
    )
    text = re.sub(
        rf"(?<=[A-Za-z0-9）])[ \t]+(?=[{cjk_or_punctuation}])",
        "",
        text,
    )
    return text


def terminology_surfaces(package: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Return titles and prose/caption surfaces in final document order by partition."""

    partitions: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for section in package.get("sections", []):
        partition = str(section.get("partition", "body"))
        if normalize_space(str(section.get("title", ""))):
            partitions[partition].append(
                {
                    "container": section,
                    "field": "title",
                    "kind": "section_title",
                    "location": f"{section.get('id', '?')}/title",
                }
            )
        for paragraph in section.get("paragraphs", []):
            partitions[partition].append(
                {
                    "container": paragraph,
                    "field": "text",
                    "kind": str(paragraph.get("surface_kind", "body_text")),
                    "location": paragraph_location(section, paragraph),
                }
            )
    return partitions


def normalize_terms(
    package: dict[str, Any],
    hard_errors: list[Issue],
    warnings: list[Issue],
    auto_fixes: list[dict[str, Any]],
) -> dict[str, Any]:
    terms = package.get("terms", [])
    policy = package.get("term_policy", {})
    abbr_map: dict[str, dict[str, Any]] = {}
    zh_map: dict[str, str] = {}
    en_map: dict[str, str] = {}
    for index, term in enumerate(terms, start=1):
        abbr = str(term.get("abbr", "")).strip()
        zh = normalize_space(str(term.get("zh", "")))
        english = normalize_space(str(term.get("en", "")))
        if term.get("exempt"):
            if abbr:
                abbr_map[abbr] = term
            continue
        if not abbr or not zh or not english:
            issue(
                hard_errors,
                "TERM_REGISTRY_INCOMPLETE",
                "A non-exempt term lacks Chinese name, English full name, or abbreviation.",
                f"terms[{index}]",
                "Complete the document-level terminology registry before drafting.",
            )
            continue
        normalized_abbr = normalize_identifier(abbr)
        if normalized_abbr in {normalize_identifier(value) for value in abbr_map}:
            existing = next(
                value for key, value in abbr_map.items() if normalize_identifier(key) == normalized_abbr
            )
            if normalize_identifier(str(existing.get("en", ""))) != normalize_identifier(english):
                issue(
                    hard_errors,
                    "ABBREVIATION_TERM_CONFLICT",
                    f"Abbreviation {abbr} maps to multiple English full names.",
                    f"terms[{index}]",
                    "Resolve the abbreviation conflict; do not choose silently.",
                )
            if normalize_identifier(str(existing.get("zh", ""))) != normalize_identifier(zh):
                issue(
                    hard_errors,
                    "ABBREVIATION_CHINESE_NAME_CONFLICT",
                    f"Abbreviation {abbr} maps to multiple Chinese names.",
                    f"terms[{index}]",
                    "Choose the school/discipline-approved Chinese name and record alternatives only as allowed aliases.",
                )
        if zh in zh_map and normalize_identifier(zh_map[zh]) != normalized_abbr:
            issue(
                hard_errors,
                "TERM_ABBREVIATION_CONFLICT",
                f"Chinese term {zh} maps to more than one abbreviation.",
                f"terms[{index}]",
                "Use the school/discipline terminology decision or ask the author.",
            )
        zh_map[zh] = abbr
        normalized_english = normalize_identifier(english)
        if normalized_english in en_map and normalize_identifier(en_map[normalized_english]) != normalized_abbr:
            issue(
                hard_errors,
                "ENGLISH_TERM_ABBREVIATION_CONFLICT",
                f"English term {english} maps to more than one abbreviation.",
                f"terms[{index}]",
                "Resolve the abbreviation choice from the school or discipline convention.",
            )
        en_map[normalized_english] = abbr
        abbr_map[abbr] = term

    partitions = terminology_surfaces(package)

    definitions: list[dict[str, str]] = []
    for partition, items in partitions.items():
        partition_policy = policy.get("partitions", {}).get(partition, {})
        should_define = partition_policy.get(
            "define",
            partition in {"zh_abstract", "en_abstract", "body"}
            or (partition == "appendix" and bool(policy.get("appendix_independent", False))),
        )
        active_terms = [
            term
            for term in terms
            if not term.get("exempt") and should_define and str(term.get("abbr", ""))
        ]

        # Normalize every form before inserting any full definition.  This two-pass
        # order prevents a short term such as CFD from rewriting the Chinese or
        # English full name inside the already-expanded definition of CFD–DEM.
        for term in sorted(active_terms, key=term_replacement_priority, reverse=True):
            abbr = str(term.get("abbr", ""))
            for surface in items:
                container = surface["container"]
                field = surface["field"]
                original = str(container.get(field, ""))
                collapsed = collapse_existing_term_definitions(original, term, abbr)
                normalized = replace_term_forms(collapsed, term, abbr)
                if normalized != original:
                    container[field] = normalized

        occurrence_indexes: list[tuple[dict[str, Any], list[int]]] = []
        for term in active_terms:
            indexes = [
                index
                for index, surface in enumerate(items)
                if term_form_present(
                    str(surface["container"].get(surface["field"], "")), term
                )
            ]
            occurrence_indexes.append((term, indexes))

        for term, term_occurrence_indexes in sorted(
            occurrence_indexes,
            key=lambda item: len(str(item[0].get("abbr", ""))),
            reverse=True,
        ):
            if term.get("exempt") or not should_define:
                continue
            abbr = str(term.get("abbr", ""))
            if not abbr:
                continue
            if not term_occurrence_indexes:
                continue
            first_index = min(term_occurrence_indexes)
            target_index = first_index
            first_surface = items[first_index]
            if first_surface["kind"] != "body_text":
                special_policy = policy.get("special_positions", {}).get(
                    first_surface["kind"], "next_body"
                )
                if special_policy == "next_body":
                    target_index = next(
                        (
                            index
                            for index in term_occurrence_indexes
                            if index > first_index and items[index]["kind"] == "body_text"
                        ),
                        -1,
                    )
                    if target_index < 0:
                        issue(
                            hard_errors,
                            "SPECIAL_TERM_WITHOUT_BODY_DEFINITION",
                            f"{abbr} first appears in {first_surface['kind']} but has no later body occurrence for definition.",
                            str(first_surface["location"]),
                            "Configure define_here or add/confirm a definition in the immediately following prose according to the school rule.",
                        )
                        continue
                elif special_policy != "define_here":
                    issue(
                        hard_errors,
                        "SPECIAL_TERM_DEFINITION_POLICY_UNRESOLVED",
                        f"Unsupported first-use policy {special_policy!r} for {first_surface['kind']}.",
                        str(first_surface["location"]),
                        "Choose define_here or next_body from the school rule; do not guess silently.",
                    )
                    continue

            target_surface = items[target_index]
            container = target_surface["container"]
            field = target_surface["field"]
            definition = canonical_term_definition(term, partition, policy)
            container[field], count = re.subn(
                rf"(?<![A-Za-z0-9–—-]){re.escape(abbr)}(?![A-Za-z0-9–—-])",
                definition,
                str(container.get(field, "")),
                count=1,
            )
            if count:
                location = str(target_surface["location"])
                definitions.append({"abbr": abbr, "partition": partition, "location": location})
                auto_fixes.append(
                    {
                        "code": "TERM_FIRST_DEFINITION_NORMALIZED",
                        "term": abbr,
                        "partition": partition,
                        "location": location,
                    }
                )

        if partition != "en_abstract":
            for surface in items:
                container = surface["container"]
                field = surface["field"]
                container[field] = normalize_chinese_term_spacing(
                    str(container.get(field, ""))
                )

    exempt = set(DEFAULT_EXEMPT_ABBREVIATIONS)
    exempt.update(str(value) for value in policy.get("exemptions", []))
    exempt.update(str(term.get("abbr")) for term in terms if term.get("exempt"))
    documented_exemptions = {
        normalize_identifier(str(term.get("abbr", "")))
        for term in terms
        if term.get("exempt") and normalize_space(str(term.get("exemption_basis", "")))
    }
    for value in policy.get("exemptions", []):
        token = str(value)
        if token in DEFAULT_EXEMPT_ABBREVIATIONS:
            continue
        if normalize_identifier(token) not in documented_exemptions:
            issue(
                warnings,
                "ABBREVIATION_EXEMPTION_UNJUSTIFIED",
                f"Abbreviation {token} is exempted without a school/discipline basis.",
                "term_policy.exemptions",
                "Record the exemption basis or restore normal first-use definition handling.",
            )
    registered_normalized = {normalize_identifier(key) for key in abbr_map}
    unknown: list[dict[str, str]] = []
    for items in terminology_surfaces(package).values():
        for surface in items:
            text = CITATION_MARKER_RE.sub(
                "", str(surface["container"].get(surface["field"], ""))
            )
            for match in ABBREVIATION_RE.finditer(text):
                token = match.group(1)
                if token in exempt or normalize_identifier(token) in registered_normalized:
                    continue
                location = str(surface["location"])
                unknown.append({"abbr": token, "location": location})
                issue(
                    hard_errors,
                    "UNREGISTERED_ABBREVIATION",
                    f"Abbreviation {token} is used without a document-level registry entry or exemption.",
                    location,
                    "Register its Chinese name, English full name, canonical form, and definition policy.",
                )
    return {"registered_count": len(terms), "definitions": definitions, "unregistered": unknown}


def render_document(
    package: dict[str, Any],
    style: str | None,
    references: dict[str, dict[str, Any]],
    key_to_canonical: dict[str, str],
    hard_errors: list[Issue],
    auto_fixes: list[dict[str, Any]],
) -> tuple[str, dict[str, Any]]:
    first_order: list[str] = []
    used_keys: set[str] = set()
    number_map: dict[str, int] = {}
    minimum_run = int(package.get("numeric_citation", {}).get("range_min", 3))
    rendered_groups: list[dict[str, Any]] = []

    for section, paragraph in all_paragraphs(package):
        location = paragraph_location(section, paragraph)
        source_text = str(paragraph.get("text", ""))
        if style == "numeric" and LEGACY_NUMERIC_RE.search(CITATION_MARKER_RE.sub("", source_text)):
            issue(
                hard_errors,
                "FIXED_NUMERIC_CITATION_IN_DRAFT",
                "A draft paragraph contains a fixed numeric citation instead of stable keys.",
                location,
                "Replace it with {{cite:stable-key}} and rerun the document compiler.",
            )

        def replace_marker(match: re.Match[str]) -> str:
            raw_keys = [value.strip() for value in match.group(1).split(",") if value.strip()]
            canonical_keys: list[str] = []
            for raw_key in raw_keys:
                if raw_key not in references:
                    issue(
                        hard_errors,
                        "CITATION_KEY_MISSING",
                        f"Citation key {raw_key!r} has no reference record.",
                        location,
                        "Add a verified reference record or remove the unsupported citation.",
                    )
                    continue
                canonical_key = key_to_canonical.get(raw_key, raw_key)
                if canonical_key not in canonical_keys:
                    canonical_keys.append(canonical_key)
                used_keys.add(canonical_key)
                if canonical_key not in first_order:
                    first_order.append(canonical_key)
            if style == "numeric":
                for canonical_key in canonical_keys:
                    if canonical_key not in number_map:
                        number_map[canonical_key] = len(number_map) + 1
                numbers = sorted(number_map[key] for key in canonical_keys if key in number_map)
                rendered = f"[{compress_numbers(numbers, minimum_run)}]" if numbers else "[引用待核验]"
            elif style == "author_year":
                labels = [author_year_label(references[key]) for key in canonical_keys]
                rendered = f"（{'；'.join(labels)}）" if labels else "（引用待核验）"
            else:
                rendered = match.group(0)
            rendered_groups.append(
                {"location": location, "input_keys": raw_keys, "canonical_keys": canonical_keys, "rendered": rendered}
            )
            return rendered

        paragraph["rendered_text"] = CITATION_MARKER_RE.sub(replace_marker, source_text)

    lines: list[str] = []
    for section in package.get("sections", []):
        title = normalize_space(str(section.get("title", "")))
        if title:
            level = max(1, min(6, int(section.get("level", 2))))
            lines.append(f"{'#' * level} {title}")
            lines.append("")
        for paragraph in section.get("paragraphs", []):
            lines.append(str(paragraph.get("rendered_text", paragraph.get("text", ""))).strip())
            lines.append("")

    cited_references = [key for key in first_order if key in used_keys]
    if cited_references:
        lines.append("## 参考文献")
        lines.append("")
        if style == "numeric":
            for key in cited_references:
                entry = normalize_space(str(references[key].get("entry", "")))
                if not entry:
                    issue(
                        hard_errors,
                        "REFERENCE_ENTRY_INCOMPLETE",
                        f"Reference {key} has no verified bibliography entry.",
                        "references",
                        "Complete verified metadata; do not fabricate missing fields.",
                    )
                    entry = "[参考文献条目待核验]"
                lines.append(f"[{number_map[key]}] {entry}")
        elif style == "author_year":
            sorted_keys = sorted(
                cited_references,
                key=lambda key: (
                    first_author(references[key]),
                    str(references[key].get("year", "")),
                    normalize_title(str(references[key].get("title", ""))),
                ),
            )
            for key in sorted_keys:
                entry = normalize_space(str(references[key].get("entry", "")))
                if not entry:
                    issue(
                        hard_errors,
                        "REFERENCE_ENTRY_INCOMPLETE",
                        f"Reference {key} has no verified bibliography entry.",
                        "references",
                        "Complete verified metadata; do not fabricate missing fields.",
                    )
                    entry = "[参考文献条目待核验]"
                lines.append(f"- {entry}")

    all_canonical = set(key_to_canonical.values())
    unused = sorted(all_canonical - used_keys)
    if unused:
        auto_fixes.append(
            {
                "code": "UNCITED_REFERENCES_OMITTED",
                "reference_keys": unused,
                "reason": "The final bibliography contains only works cited in the final body.",
            }
        )
    citation_report = {
        "first_appearance_order": [
            {"canonical_key": key, "number": number_map.get(key)} for key in first_order
        ],
        "rendered_groups": rendered_groups,
        "unused_reference_keys": unused,
        "bibliography_keys": cited_references,
    }
    return "\n".join(lines).rstrip() + "\n", citation_report


def compile_package(raw_package: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    package = copy.deepcopy(raw_package)
    hard_errors: list[Issue] = []
    warnings: list[Issue] = []
    auto_fixes: list[dict[str, Any]] = []

    style = detect_citation_style(package, hard_errors)
    references = references_by_key(package, hard_errors)
    key_to_canonical, canonical, duplicate_groups = deduplicate_references(references, warnings)
    for key, canonical_key in key_to_canonical.items():
        if canonical_key in canonical:
            references[key] = canonical[canonical_key]
    if duplicate_groups:
        auto_fixes.append(
            {"code": "DUPLICATE_REFERENCES_MERGED", "groups": duplicate_groups}
        )

    output_surface_report = audit_output_surfaces(package, hard_errors)
    source_report = audit_sources_and_research_status(
        package, references, key_to_canonical, hard_errors, warnings
    )
    evidence_report = audit_claim_evidence(
        package, key_to_canonical, hard_errors, warnings
    )
    term_report = normalize_terms(package, hard_errors, warnings, auto_fixes)
    markdown, citation_report = render_document(
        package,
        style,
        references,
        key_to_canonical,
        hard_errors,
        auto_fixes,
    )

    hard_errors = list(dict.fromkeys(hard_errors))
    warnings = list(dict.fromkeys(warnings))
    report = {
        "schema_version": 1,
        "status": "blocked" if hard_errors else "pass",
        "citation_style": style,
        "hard_errors": [item.as_dict() for item in hard_errors],
        "warnings": [item.as_dict() for item in warnings],
        "auto_fixes": auto_fixes,
        "citation_audit": citation_report,
        "reference_deduplication": {
            "input_reference_count": len(references),
            "canonical_reference_count": len(canonical),
            "duplicate_groups": duplicate_groups,
        },
        "source_isolation": source_report,
        "output_surface": output_surface_report,
        "claim_evidence": evidence_report,
        "terminology": term_report,
        "author_confirmation_required": [
            item.as_dict()
            for item in hard_errors + warnings
            if item.code
            in {
                "POSSIBLE_REFERENCE_COLLISION",
                "RESEARCH_STATUS_UNKNOWN_SOURCE",
                "AUTHORSHIP_CLASS_CONFLICT",
                "ABBREVIATION_TERM_CONFLICT",
                "ABBREVIATION_CHINESE_NAME_CONFLICT",
                "TERM_ABBREVIATION_CONFLICT",
                "ENGLISH_TERM_ABBREVIATION_CONFLICT",
                "ABBREVIATION_EXEMPTION_UNJUSTIFIED",
                "CITATION_STYLE_UNRESOLVED",
                "RESEARCH_STATUS_CITATION_UNCLASSIFIED",
                "SPECIAL_TERM_WITHOUT_BODY_DEFINITION",
                "SPECIAL_TERM_DEFINITION_POLICY_UNRESOLVED",
            }
        ],
    }
    return markdown, report


def self_test() -> int:
    package: dict[str, Any] = {
        "citation_style": "numeric",
        "numeric_citation": {"range_min": 2},
        "author_identity": {"names": ["测试作者"]},
        "term_policy": {"partitions": {"body": {"define": True}}},
        "terms": [
            {
                "zh": "计算流体动力学",
                "en": "computational fluid dynamics",
                "abbr": "CFD",
                "aliases": [],
            }
        ],
        "references": [
            {
                "key": "r2",
                "title": "Second study",
                "authors": ["Li"],
                "year": 2022,
                "doi": "10.0000/r2",
                "entry": "Li. Second study[J]. 2022.",
            },
            {
                "key": "r1",
                "title": "First study",
                "authors": ["Wang"],
                "year": 2021,
                "doi": "10.0000/r1",
                "entry": "Wang. First study[J]. 2021.",
            },
            {
                "key": "r1-variant",
                "title": "First Study.",
                "authors": ["Wang"],
                "year": 2021,
                "doi": "https://doi.org/10.0000/R1",
                "entry": "Wang. First study[J]. 2021.",
            },
        ],
        "sources": [
            {"id": "s1", "source_class": "external_academic", "reference_key": "r1"},
            {"id": "s2", "source_class": "external_academic", "reference_key": "r2"},
        ],
        "claims": [
            {
                "id": "c1",
                "type": "consensus",
                "evidence": [
                    {"source_id": "s1", "relation": "direct", "supports": "first result"},
                    {"source_id": "s2", "relation": "direct", "supports": "second result"},
                ],
            },
            {
                "id": "gap",
                "type": "research_gap",
                "evidence": [
                    {"source_id": "s1", "relation": "review", "supports": "scope boundary"}
                ],
            },
        ],
        "sections": [
            {
                "id": "2.1",
                "title": "研究现状",
                "kind": "research_status",
                "partition": "body",
                "paragraphs": [
                    {
                        "id": "p1",
                        "function": "consensus",
                        "text": "CFD 研究形成两类认识{{cite:r2,r1,r1-variant}}。",
                        "source_ids": ["s1", "s2"],
                        "claim_ids": ["c1"],
                    },
                    {
                        "id": "p2",
                        "function": "synthesis_existing_gap",
                        "synthesis_components": ["existing", "gap"],
                        "text": "既有证据仍受研究范围限制{{cite:r1}}。",
                        "source_ids": ["s1"],
                        "claim_ids": ["gap"],
                    },
                    {
                        "id": "p3",
                        "function": "synthesis_entry",
                        "synthesis_components": ["entry"],
                        "text": "本文据此限定研究问题。",
                        "source_ids": [],
                        "claim_ids": [],
                    },
                ],
            }
        ],
    }
    markdown, report = compile_package(package)
    if report["status"] != "pass":
        print(json.dumps(report, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1
    required = [
        "计算流体动力学（computational fluid dynamics，CFD）",
        "[1-2]",
        "[2]",
        "[1] Li. Second study[J]. 2022.",
        "[2] Wang. First study[J]. 2021.",
    ]
    if not all(value in markdown for value in required):
        print(markdown, file=sys.stderr)
        return 1
    groups = report["reference_deduplication"]["duplicate_groups"]
    if not groups:
        print("self-test expected a duplicate merge", file=sys.stderr)
        return 1
    print("thesis document pipeline self-test passed")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="structured thesis package JSON")
    parser.add_argument("--output", type=Path, help="compiled Markdown output")
    parser.add_argument("--report", type=Path, help="JSON audit report")
    parser.add_argument("--json", action="store_true", help="print the audit report as JSON")
    parser.add_argument("--strict", action="store_true", help="exit non-zero on hard errors")
    parser.add_argument("--self-test", action="store_true")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.self_test:
        return self_test()
    if args.input is None:
        raise SystemExit("input JSON is required unless --self-test is used")
    try:
        package = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"document pipeline input error: {exc}", file=sys.stderr)
        return 2
    markdown, report = compile_package(package)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(markdown, encoding="utf-8")
    elif not args.json:
        print(markdown, end="")
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if args.strict and report["status"] != "pass" else 0


if __name__ == "__main__":
    sys.exit(main())
