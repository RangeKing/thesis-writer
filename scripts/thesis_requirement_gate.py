#!/usr/bin/env python3
"""Verify quantitative chapter requirements and thesis-facing cleanliness.

The checker intentionally reports several count metrics. A writing run must freeze
one metric before drafting instead of switching metrics after seeing the result.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import zipfile
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
from xml.etree import ElementTree


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from thesis_surface_gate import find_surface_traces


WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

INTERNAL_TRACE_RE = re.compile(
    r"(/Users/|\\Users\\|\bworkspace\b|\bcheckpoint\b|\btask packet\b|"
    r"\bsource coverage\b|\b[a-zA-Z0-9_-]+\.py\b|"
    r"\b[a-zA-Z0-9_-]+\.(?:csv|xlsx|json|md)\b|scripts?/|"
    r"工作区|任务包|当前材料包|材料包(?:中|里的|提供的)?|本轮生成|"
    r"支撑论文|支持论文|三篇论文|所给材料|用户提供(?:的)?材料|"
    r"根据(?:用户)?提供(?:的)?附件|内部证据|内部来源标签)",
    re.IGNORECASE,
)

REFERENCE_ENTRY_RE = re.compile(r"(?m)^\s*\[(\d+)\]\s*(\S.+?)\s*$")
FIGURE_CAPTION_RE = re.compile(
    r"(?m)^\s*图\s*([0-9一二三四五六七八九十]+(?:[-—–.][0-9一二三四五六七八九十]+)?)"
    r"(?:\s+|[：:])\S.+$"
)
IN_TEXT_CITATION_RE = re.compile(r"\[([0-9]+(?:\s*[-—–,，]\s*[0-9]+)*)\]")
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
LATIN_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:[-_./][A-Za-z0-9]+)*")


@dataclass
class DocumentStats:
    cjk_chars: int
    non_whitespace_chars: int
    word_units: int
    reference_count: int
    reference_ids: list[int]
    in_text_reference_ids: list[int]
    cited_reference_count: int
    uncited_reference_ids: list[int]
    missing_reference_ids: list[int]
    figure_caption_count: int
    figure_ids: list[str]
    embedded_media_count: int | None
    internal_trace_hits: list[str]


def extract_docx(path: Path) -> tuple[str, int]:
    with zipfile.ZipFile(path) as archive:
        document_xml = archive.read("word/document.xml")
        media_count = len(
            [name for name in archive.namelist() if name.startswith("word/media/")]
        )
    root = ElementTree.fromstring(document_xml)
    paragraphs: list[str] = []
    for paragraph in root.iter(f"{{{WORD_NS}}}p"):
        text = "".join(
            node.text or "" for node in paragraph.iter(f"{{{WORD_NS}}}t")
        )
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs), media_count


def read_document(path: Path) -> tuple[str, int | None]:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return extract_docx(path)
    if suffix in {".md", ".txt"}:
        return path.read_text(encoding="utf-8"), None
    raise ValueError("supported input types are .docx, .md, and .txt")


def select_scope(text: str, start_pattern: str | None, end_pattern: str | None) -> str:
    start = 0
    if start_pattern:
        match = re.search(start_pattern, text, flags=re.MULTILINE)
        if not match:
            raise ValueError(f"section start pattern not found: {start_pattern}")
        start = match.start()

    end = len(text)
    if end_pattern:
        match = re.search(end_pattern, text[start + 1 :], flags=re.MULTILINE)
        if not match:
            raise ValueError(f"section end pattern not found: {end_pattern}")
        end = start + 1 + match.start()
    return text[start:end]


def expand_citation_ids(raw: str) -> set[int]:
    ids: set[int] = set()
    for part in re.split(r"[,，]", raw):
        part = part.strip()
        range_match = re.fullmatch(r"(\d+)\s*[-—–]\s*(\d+)", part)
        if range_match:
            first, last = (int(value) for value in range_match.groups())
            if first <= last and last - first <= 500:
                ids.update(range(first, last + 1))
            continue
        if part.isdigit():
            ids.add(int(part))
    return ids


def internal_trace_snippets(text: str, limit: int = 12) -> list[str]:
    hits: list[str] = []
    for surface_hit in find_surface_traces(text, limit=limit):
        snippet = f"{surface_hit['code']}: {surface_hit['snippet']}"
        if snippet not in hits:
            hits.append(snippet)
        if len(hits) >= limit:
            return hits

    for match in INTERNAL_TRACE_RE.finditer(text):
        snippet = re.sub(
            r"\s+", " ", text[max(0, match.start() - 28) : match.end() + 28]
        ).strip()
        if snippet not in hits:
            hits.append(snippet)
        if len(hits) >= limit:
            break
    return hits


def measure(text: str, embedded_media_count: int | None) -> DocumentStats:
    reference_matches = list(REFERENCE_ENTRY_RE.finditer(text))
    reference_ids = sorted({int(match.group(1)) for match in reference_matches})

    bibliography_start = min(
        (match.start() for match in reference_matches), default=len(text)
    )
    body_text = text[:bibliography_start]
    cited_ids: set[int] = set()
    for match in IN_TEXT_CITATION_RE.finditer(body_text):
        cited_ids.update(expand_citation_ids(match.group(1)))

    figure_ids = list(dict.fromkeys(FIGURE_CAPTION_RE.findall(text)))
    # A bibliography is not thesis body length. When the measured scope reaches
    # the reference list, exclude it rather than letting extra entries inflate
    # a chapter-length gate.
    cjk_chars = len(CJK_RE.findall(body_text))
    non_whitespace_chars = len(re.sub(r"\s+", "", body_text))
    latin_words = len(LATIN_WORD_RE.findall(CJK_RE.sub(" ", body_text)))
    reference_id_set = set(reference_ids)

    return DocumentStats(
        cjk_chars=cjk_chars,
        non_whitespace_chars=non_whitespace_chars,
        word_units=cjk_chars + latin_words,
        reference_count=len(reference_ids),
        reference_ids=reference_ids,
        in_text_reference_ids=sorted(cited_ids),
        cited_reference_count=len(reference_id_set & cited_ids),
        uncited_reference_ids=sorted(reference_id_set - cited_ids),
        missing_reference_ids=sorted(cited_ids - reference_id_set),
        figure_caption_count=len(figure_ids),
        figure_ids=figure_ids,
        embedded_media_count=embedded_media_count,
        internal_trace_hits=internal_trace_snippets(text),
    )


def metric_value(stats: DocumentStats, metric: str) -> int:
    return int(getattr(stats, metric.replace("-", "_")))


def measure_artifact(
    full_text: str, scoped_text: str, embedded_media_count: int | None
) -> DocumentStats:
    """Measure length/figure captions in scope and bibliography/cleanliness globally."""
    scoped = measure(scoped_text, embedded_media_count)
    full = measure(full_text, embedded_media_count)
    return replace(
        scoped,
        reference_count=full.reference_count,
        reference_ids=full.reference_ids,
        in_text_reference_ids=full.in_text_reference_ids,
        cited_reference_count=full.cited_reference_count,
        uncited_reference_ids=full.uncited_reference_ids,
        missing_reference_ids=full.missing_reference_ids,
        embedded_media_count=full.embedded_media_count,
        internal_trace_hits=full.internal_trace_hits,
    )


def add_gate(
    gates: list[dict[str, Any]], name: str, required: Any, actual: Any, passed: bool
) -> None:
    gates.append(
        {"name": name, "required": required, "actual": actual, "passed": passed}
    )


def evaluate(args: argparse.Namespace) -> dict[str, Any]:
    raw_text, media_count = read_document(args.input)
    scoped_text = select_scope(raw_text, args.section_start, args.section_end)
    stats = measure_artifact(raw_text, scoped_text, media_count)

    baseline_stats: DocumentStats | None = None
    if args.baseline:
        baseline_text, baseline_media = read_document(args.baseline)
        baseline_scope = select_scope(
            baseline_text, args.section_start, args.section_end
        )
        baseline_stats = measure_artifact(baseline_text, baseline_scope, baseline_media)

    gates: list[dict[str, Any]] = []
    current_metric = metric_value(stats, args.metric)
    baseline_metric = metric_value(baseline_stats, args.metric) if baseline_stats else 0

    if args.min_chars is not None:
        add_gate(gates, "minimum_scope_length", args.min_chars, current_metric, current_metric >= args.min_chars)
    if args.min_added_chars is not None:
        if not baseline_stats:
            add_gate(gates, "minimum_added_length", args.min_added_chars, None, False)
        else:
            delta = current_metric - baseline_metric
            add_gate(gates, "minimum_added_length", args.min_added_chars, delta, delta >= args.min_added_chars)
    if args.min_references is not None:
        add_gate(gates, "minimum_references", args.min_references, stats.reference_count, stats.reference_count >= args.min_references)
    if args.min_added_references is not None:
        if not baseline_stats:
            add_gate(gates, "minimum_added_references", args.min_added_references, None, False)
        else:
            delta = stats.reference_count - baseline_stats.reference_count
            add_gate(gates, "minimum_added_references", args.min_added_references, delta, delta >= args.min_added_references)
    if args.min_figures is not None:
        add_gate(gates, "minimum_figure_captions", args.min_figures, stats.figure_caption_count, stats.figure_caption_count >= args.min_figures)
    if args.min_embedded_media is not None:
        actual_media = stats.embedded_media_count
        add_gate(gates, "minimum_embedded_media", args.min_embedded_media, actual_media, actual_media is not None and actual_media >= args.min_embedded_media)
    reference_integrity_required = (
        args.require_cited_references
        or args.min_references is not None
        or args.min_added_references is not None
    )
    if reference_integrity_required:
        add_gate(gates, "all_bibliography_entries_cited", 0, len(stats.uncited_reference_ids), not stats.uncited_reference_ids)
        add_gate(gates, "all_in_text_citations_have_entries", 0, len(stats.missing_reference_ids), not stats.missing_reference_ids)
    if not args.allow_internal_trace:
        add_gate(gates, "no_internal_trace", 0, len(stats.internal_trace_hits), not stats.internal_trace_hits)

    passed = all(gate["passed"] for gate in gates)
    result: dict[str, Any] = {
        "status": "pass" if passed else "blocked",
        "input": str(args.input),
        "scope": {
            "section_start": args.section_start,
            "section_end": args.section_end,
            "length_metric": args.metric,
        },
        "stats": asdict(stats),
        "gates": gates,
    }
    if baseline_stats:
        result["baseline"] = str(args.baseline)
        result["baseline_stats"] = asdict(baseline_stats)
        result["deltas"] = {
            "selected_length_metric": current_metric - baseline_metric,
            "reference_count": stats.reference_count - baseline_stats.reference_count,
            "figure_caption_count": stats.figure_caption_count - baseline_stats.figure_caption_count,
            "embedded_media_count": (
                None
                if stats.embedded_media_count is None
                or baseline_stats.embedded_media_count is None
                else stats.embedded_media_count - baseline_stats.embedded_media_count
            ),
        }
    return result


def run_self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="thesis-requirement-gate-") as temp_dir:
        root = Path(temp_dir)
        baseline = root / "baseline.md"
        target = root / "target.md"
        baseline.write_text(
            "第一章 绪论\n基线文字[1]。\n第二章 方法\n参考文献\n[1] 作者. 题名[J]. 2020.\n",
            encoding="utf-8",
        )
        target.write_text(
            "第一章 绪论\n基线文字与新增论证[1-2]。\n图1-1 研究框架示意图\n第二章 方法\n参考文献\n[1] 作者. 题名[J]. 2020.\n[2] 作者. 新题名[J]. 2024.\n",
            encoding="utf-8",
        )
        args = argparse.Namespace(
            input=target,
            baseline=baseline,
            section_start=r"^第一章",
            section_end=r"^第二章",
            metric="non_whitespace_chars",
            min_chars=30,
            min_added_chars=10,
            min_references=2,
            min_added_references=1,
            min_figures=1,
            min_embedded_media=None,
            require_cited_references=True,
            allow_internal_trace=False,
        )
        passing = evaluate(args)
        if passing["status"] != "pass":
            print(json.dumps(passing, ensure_ascii=False, indent=2), file=sys.stderr)
            return 1

        target.write_text(
            "第一章\n正文只引用第一项[1]。\n参考文献\n"
            "[1] 作者. 题名[J]. 2020.\n[2] 作者. 未引用题名[J]. 2024.\n",
            encoding="utf-8",
        )
        args.section_start = None
        args.section_end = None
        args.min_chars = None
        args.min_added_chars = None
        args.min_references = 2
        args.min_added_references = None
        args.min_figures = None
        args.require_cited_references = False
        uncited = evaluate(args)
        if uncited["status"] != "blocked":
            print("self-test expected reference target to enforce citation matching", file=sys.stderr)
            return 1

        target.write_text("第一章\n正文来自三篇论文和当前材料包。\n", encoding="utf-8")
        args.min_references = None
        blocked = evaluate(args)
        if blocked["status"] != "blocked":
            print("self-test expected internal-trace gate to block", file=sys.stderr)
            return 1

        target.write_text(
            "大纲要求登记颗粒表面能，但核心论文没有报告三类颗粒在硅油中的"
            "表面能、Hamaker 常数或接触角测量。为避免把材料手册值当作本批"
            "样品证据，本章不补录名义表面能。\n",
            encoding="utf-8",
        )
        surface_blocked = evaluate(args)
        if surface_blocked["status"] != "blocked" or not any(
            "OUTLINE_REQUIREMENT_NARRATION" in hit
            for hit in surface_blocked["stats"]["internal_trace_hits"]
        ):
            print("self-test expected thesis-surface process narration to block", file=sys.stderr)
            return 1

        target.write_text(
            "本研究未对三类颗粒的界面参数进行独立测量，因此现有结果仅支持"
            "讨论材料—液相—表面状态的复合效应，不能识别单一表面能参数的"
            "独立贡献。\n",
            encoding="utf-8",
        )
        scientific_boundary = evaluate(args)
        if scientific_boundary["status"] != "pass":
            print("self-test incorrectly blocked a scientific limitation", file=sys.stderr)
            return 1

    print("thesis requirement gate self-test passed")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Check thesis chapter length, reference, figure, internal-trace, and "
            "thesis-output-surface requirements."
        )
    )
    parser.add_argument("input", nargs="?", type=Path, help="target .docx, .md, or .txt")
    parser.add_argument("--baseline", type=Path, help="baseline artifact for delta gates")
    parser.add_argument("--section-start", help="regex marking the start of the measured scope")
    parser.add_argument("--section-end", help="regex marking the end of the measured scope")
    parser.add_argument(
        "--metric",
        choices=("cjk_chars", "non_whitespace_chars", "word_units"),
        default="non_whitespace_chars",
        help="length metric frozen for the run",
    )
    parser.add_argument("--min-chars", type=int)
    parser.add_argument("--min-added-chars", type=int)
    parser.add_argument("--min-references", type=int)
    parser.add_argument("--min-added-references", type=int)
    parser.add_argument("--min-figures", type=int)
    parser.add_argument("--min-embedded-media", type=int)
    parser.add_argument(
        "--require-cited-references",
        action="store_true",
        help=(
            "require bidirectional正文—文末 citation matching even without a "
            "reference-count target; reference-count targets enable this automatically"
        ),
    )
    parser.add_argument(
        "--allow-internal-trace",
        action="store_true",
        help="report but do not block on internal source/process labels",
    )
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    parser.add_argument("--self-test", action="store_true")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    if args.input is None:
        parser.error("input is required unless --self-test is used")
    try:
        result = evaluate(args)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ElementTree.ParseError) as exc:
        print(f"requirement gate error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        stats = result["stats"]
        print(
            f"status={result['status']} metric={args.metric} "
            f"cjk_chars={stats['cjk_chars']} non_whitespace_chars={stats['non_whitespace_chars']} "
            f"word_units={stats['word_units']} references={stats['reference_count']} "
            f"figure_captions={stats['figure_caption_count']} "
            f"embedded_media={stats['embedded_media_count']} "
            f"internal_trace_hits={len(stats['internal_trace_hits'])}"
        )
        for gate in result["gates"]:
            state = "PASS" if gate["passed"] else "BLOCK"
            print(
                f"{state}: {gate['name']} required={gate['required']} actual={gate['actual']}"
            )
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
