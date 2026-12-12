#!/usr/bin/env python3
"""Scan Chinese/English thesis files (.md, .txt, .tex, .docx) for mechanical
terminology, numeric precision, and equivalent-unit drift."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import tempfile
from typing import Iterable, Sequence
from xml.etree import ElementTree
import zipfile


WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

DEFAULT_TERM_GROUPS: dict[str, tuple[str, ...]] = {
    "zh-self-reference": ("本文", "本研究", "本论文", "笔者"),
    "en-self-reference": ("this study", "this work", "this thesis", "this dissertation"),
    "dispersion-label": ("standard deviation", "SD", "s.d.", "Std"),
    "zh-interval-terminology": ("置信区间", "预测区间", "可信区间"),
    "en-interval-terminology": (
        "confidence interval",
        "prediction interval",
        "credible interval",
    ),
}

UNIT_DIMENSIONS: dict[str, tuple[str, Decimal]] = {
    "um": ("length", Decimal("0.000001")),
    "μm": ("length", Decimal("0.000001")),
    "µm": ("length", Decimal("0.000001")),
    "mm": ("length", Decimal("0.001")),
    "cm": ("length", Decimal("0.01")),
    "m": ("length", Decimal("1")),
    "km": ("length", Decimal("1000")),
    "ug": ("mass", Decimal("0.000001")),
    "μg": ("mass", Decimal("0.000001")),
    "µg": ("mass", Decimal("0.000001")),
    "mg": ("mass", Decimal("0.001")),
    "g": ("mass", Decimal("1")),
    "kg": ("mass", Decimal("1000")),
    "ms": ("time", Decimal("0.001")),
    "s": ("time", Decimal("1")),
    "min": ("time", Decimal("60")),
    "h": ("time", Decimal("3600")),
}

CANONICAL_UNIT_NAME: dict[str, str] = {
    "μm": "um",
    "µm": "um",
    "μg": "ug",
    "µg": "ug",
}

DIMENSION_BASE_UNIT: dict[str, str] = {
    "length": "m",
    "mass": "g",
    "time": "s",
}

LATEX_EXTENSIONS = {".tex", ".ltx", ".sty", ".cls"}

FENCE_RE = re.compile(r"^\s*(?:```|~~~)")
LATEX_COMMENT_RE = re.compile(r"(?<!\\)%.*$")
HEADING_NUMBER_RE = re.compile(r"^\s*#{1,6}\s*\d+(?:\.\d+)*\b")
DOI_OR_URL_RE = re.compile(r"(?:https?://\S+|10\.\d{4,9}/\S+)", re.I)
ISO_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
ZH_DATE_RE = re.compile(r"\d{4}\s*年(?:\s*\d{1,2}\s*月(?:\s*\d{1,2}\s*日)?)?")
CITE_BRACKET_RE = re.compile(r"\[\s*\d+(?:\s*[-–,，]\s*\d+)*\s*\]")
LABEL_REF_RE = re.compile(
    r"(?:第\s*\d+(?:\.\d+)*\s*[章节条页段]|"
    r"[图表式]\s*[（(]?\s*\d+(?:[-–.]\d+)*\s*[)）]?|"
    r"公式\s*[（(]?\s*\d+(?:[-–.]\d+)*\s*[)）]?|"
    r"(?:Fig(?:ure)?\.?|Table|Eq(?:uation)?\.?|Section|Chapter)\s*\(?\s*\d+(?:[-–.]\d+)*\s*\)?)",
    re.I,
)
MULTI_DOT_SECTION_RE = re.compile(r"(?<![A-Za-z0-9])\d+\.\d+\.\d+(?:\.\d+)*(?![A-Za-z0-9])")

NUMBER_RE = re.compile(
    r"(?<![A-Za-z0-9_./-])([+-]?(?:\d+\.\d+|\d+))(?![A-Za-z0-9_./-]|\.\d)"
)
UNIT_RE = re.compile(
    r"(?<![A-Za-z0-9_./-])(\d+(?:\.\d+)?)\s*(?:\\,\s*)?"
    r"(?:\\(?:mathrm|text)\s*\{\s*)?"
    r"(μm|µm|um|mm|cm|km|m|μg|µg|ug|mg|kg|g|ms|min|s|h)"
    r"(?:\s*\})?(?![A-Za-z])"
)  # case-sensitive: avoids matching mM (millimolar), M (molar), or S (siemens)


@dataclass(frozen=True)
class Occurrence:
    path: str
    line: int
    token: str

    def format(self) -> str:
        return f"{self.path}:{self.line}: {self.token}"


@dataclass(frozen=True)
class Finding:
    code: str
    message: str
    evidence: tuple[str, ...]


def read_docx_text(path: Path) -> str:
    """Extract paragraph and table text from a .docx archive without extra deps."""
    lines: list[str] = []
    with zipfile.ZipFile(path) as archive:
        xml_bytes = archive.read("word/document.xml")
    root = ElementTree.fromstring(xml_bytes)
    p_tag = f"{{{WORD_NS}}}p"
    t_tag = f"{{{WORD_NS}}}t"
    for para in root.iter(p_tag):
        parts = [node.text for node in para.iter(t_tag) if node.text]
        text = "".join(parts).strip()
        if text:
            lines.append(text)
    return "\n".join(lines)


def read_sources(paths: Sequence[Path]) -> dict[Path, str]:
    sources: dict[Path, str] = {}
    for path in paths:
        if path.suffix.lower() == ".docx":
            sources[path] = read_docx_text(path)
        else:
            sources[path] = path.read_text(encoding="utf-8", errors="replace")
    return sources


def visible_lines(text: str, *, is_latex: bool = False) -> Iterable[tuple[int, str]]:
    """Yield (1-based line_number, line) outside fenced code blocks and LaTeX comments."""
    in_fence = False
    for line_no, raw in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(raw):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        cleaned = LATEX_COMMENT_RE.sub("", raw) if is_latex else raw
        yield line_no, cleaned


def _is_ascii_word_char(ch: str) -> bool:
    return ch.isascii() and (ch.isalnum() or ch == "_")


def _phrase_regex(phrase: str) -> re.Pattern[str]:
    escaped = re.escape(phrase).replace(r"\ ", r"\s+")
    prefix = r"(?<![A-Za-z0-9_-])" if _is_ascii_word_char(phrase[0]) else ""
    suffix = r"(?![A-Za-z0-9_-])" if _is_ascii_word_char(phrase[-1]) else ""
    if phrase == "本文":
        suffix = r"(?!献)"
    flags = re.I if phrase.isascii() else 0
    return re.compile(prefix + escaped + suffix, flags)


def check_term_groups(
    sources: dict[Path, str],
    groups: dict[str, tuple[str, ...]],
) -> list[Finding]:
    findings: list[Finding] = []
    for name, variants in groups.items():
        matched: list[tuple[str, list[Occurrence]]] = []
        for variant in variants:
            pattern = _phrase_regex(variant)
            hits: list[Occurrence] = []
            for path, text in sources.items():
                is_latex = path.suffix.lower() in LATEX_EXTENSIONS
                for line_no, line in visible_lines(text, is_latex=is_latex):
                    for m in pattern.finditer(line):
                        hits.append(Occurrence(str(path), line_no, m.group(0)))
            if hits:
                matched.append((variant, hits))
        if len(matched) < 2:
            continue
        summary = ", ".join(f"{v}={len(items)}" for v, items in matched)
        evidence = tuple(occ.format() for _, items in matched for occ in items[:3])
        findings.append(
            Finding(
                code="TERM_DRIFT",
                message=f"term group '{name}' mixes variants: {summary}",
                evidence=evidence,
            )
        )
    return findings


def _decimal_places(token: str) -> int:
    unsigned = token.lstrip("+-")
    return len(unsigned.partition(".")[2]) if "." in unsigned else 0


def _sanitize_for_numbers(line: str) -> str:
    text = HEADING_NUMBER_RE.sub(" ", line)
    text = DOI_OR_URL_RE.sub(" ", text)
    text = ISO_DATE_RE.sub(" ", text)
    text = ZH_DATE_RE.sub(" ", text)
    text = CITE_BRACKET_RE.sub(" ", text)
    text = LABEL_REF_RE.sub(" ", text)
    text = MULTI_DOT_SECTION_RE.sub(" ", text)
    return text


def check_precision_drift(sources: dict[Path, str]) -> list[Finding]:
    """Flag identical numeric values written at inconsistent decimal places."""
    seen: dict[Decimal, dict[int, list[Occurrence]]] = {}
    for path, text in sources.items():
        is_latex = path.suffix.lower() in LATEX_EXTENSIONS
        for line_no, line in visible_lines(text, is_latex=is_latex):
            sanitized = _sanitize_for_numbers(line)
            for m in NUMBER_RE.finditer(sanitized):
                token = m.group(1)
                try:
                    value = Decimal(token)
                except InvalidOperation:
                    continue
                if value == 0:
                    continue
                places = _decimal_places(token)
                seen.setdefault(value.normalize(), {}).setdefault(places, []).append(
                    Occurrence(str(path), line_no, token)
                )

    findings: list[Finding] = []
    for value, by_places in sorted(seen.items()):
        if len(by_places) < 2:
            continue
        if abs(value) <= 2 and set(by_places.keys()) == {0, 1}:
            continue
        summary = ", ".join(
            f"{places} dp={len(items)}" for places, items in sorted(by_places.items())
        )
        evidence = tuple(
            occ.format()
            for _, items in sorted(by_places.items())
            for occ in items[:3]
        )
        findings.append(
            Finding(
                code="PRECISION_DRIFT",
                message=f'value {format(value, "f")} appears with mixed precision: {summary}',
                evidence=evidence,
            )
        )
    return findings


def check_unit_drift(sources: dict[Path, str]) -> list[Finding]:
    """Flag identical physical quantities expressed in multiple units."""
    seen: dict[tuple[str, Decimal], dict[str, list[Occurrence]]] = {}
    for path, text in sources.items():
        is_latex = path.suffix.lower() in LATEX_EXTENSIONS
        for line_no, line in visible_lines(text, is_latex=is_latex):
            sanitized = DOI_OR_URL_RE.sub(" ", line)
            for m in UNIT_RE.finditer(sanitized):
                raw_num, raw_unit = m.groups()
                dimension, factor = UNIT_DIMENSIONS[raw_unit]
                quantity = Decimal(raw_num) * factor
                if quantity == 0:
                    continue
                unit = CANONICAL_UNIT_NAME.get(raw_unit, raw_unit)
                key = (dimension, quantity.normalize())
                seen.setdefault(key, {}).setdefault(unit, []).append(
                    Occurrence(str(path), line_no, m.group(0))
                )

    findings: list[Finding] = []
    for (dimension, base_value), by_unit in sorted(seen.items()):
        if len(by_unit) < 2:
            continue
        summary = ", ".join(
            f"{unit}={len(items)}" for unit, items in sorted(by_unit.items())
        )
        evidence = tuple(
            occ.format()
            for _, items in sorted(by_unit.items())
            for occ in items[:3]
        )
        base_unit = DIMENSION_BASE_UNIT[dimension]
        findings.append(
            Finding(
                code="UNIT_DRIFT",
                message=(
                    f'equivalent {dimension} {format(base_value, "f")} {base_unit} '
                    f"appears in multiple units: {summary}"
                ),
                evidence=evidence,
            )
        )
    return findings


def parse_term_group(raw: str) -> tuple[str, tuple[str, ...]]:
    name, sep, body = raw.partition("=")
    variants = tuple(item.strip() for item in body.split("|") if item.strip())
    if not sep or not name.strip() or len(variants) < 2:
        raise argparse.ArgumentTypeError(
            "term group must use NAME=variant1|variant2 with at least two variants"
        )
    return name.strip(), variants


def run_checks(
    paths: Sequence[Path],
    term_groups: dict[str, tuple[str, ...]] | None = None,
) -> list[Finding]:
    sources = read_sources(paths)
    findings = check_term_groups(sources, term_groups or {})
    findings.extend(check_precision_drift(sources))
    findings.extend(check_unit_drift(sources))
    return findings


def run_self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="thesis-consistency-selftest-") as tmp:
        root = Path(tmp)
        sample = root / "chapter.md"
        sample.write_text(
            "## 3.2 实验结果\n"
            "本文分析了2025年采集的样本，图3-1显示预测准确率达到84.2%。\n"
            "本研究进一步复核表3-1发现准确率为84.20%，响应时间为500 ms（另见0.5 s）。\n",
            encoding="utf-8",
        )
        findings = run_checks([sample], dict(DEFAULT_TERM_GROUPS))
        codes = {item.code for item in findings}
        expected = {"TERM_DRIFT", "PRECISION_DRIFT", "UNIT_DRIFT"}
        if not expected.issubset(codes):
            raise AssertionError(f"Expected {expected}, got {codes}")

        clean = root / "clean.md"
        clean.write_text(
            "## 3.1 方法概述\n"
            "本文于2025年完成采集，图3-1与表3-1均报告准确率为84.20%，耗时0.5 s [1-3]。\n",
            encoding="utf-8",
        )
        clean_findings = run_checks([clean], dict(DEFAULT_TERM_GROUPS))
        if clean_findings:
            raise AssertionError(f"Unexpected findings on clean text: {clean_findings}")
    print("Self-test passed!")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Check thesis files (.md, .txt, .tex, .docx) for mechanical terminology, "
            "precision, and equivalent-unit drift."
        )
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="Text, Markdown, LaTeX, or DOCX files to scan",
    )
    parser.add_argument(
        "--term-group",
        action="append",
        default=[],
        type=parse_term_group,
        metavar="NAME=V1|V2",
        help="Add a thesis-specific terminology group (repeatable).",
    )
    parser.add_argument(
        "--no-defaults",
        action="store_true",
        help="Disable built-in self-reference, dispersion-label, and interval groups.",
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Exit with code 1 when any warning is reported.",
    )
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-test.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.self_test:
        return run_self_test()
    if not args.paths:
        raise SystemExit("Provide at least one file path or pass --self-test.")

    groups: dict[str, tuple[str, ...]] = {} if args.no_defaults else dict(DEFAULT_TERM_GROUPS)
    groups.update(dict(args.term_group))
    findings = run_checks(args.paths, groups)

    if args.as_json:
        print(json.dumps([asdict(item) for item in findings], ensure_ascii=False, indent=2))
    elif findings:
        for item in findings:
            print(f"{item.code}\t{item.message}")
            for loc in item.evidence:
                print(f"  {loc}")
    else:
        print("No mechanical consistency warnings found.")

    return 1 if findings and args.fail_on_findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
