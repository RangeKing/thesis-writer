#!/usr/bin/env python3
"""Smoke-check thesis-facing DOCX exports for common final-package drift."""

from __future__ import annotations

import argparse
import html
import re
import sys
import zipfile
from pathlib import Path


FORMULA_LIKE_RE = re.compile(
    r"(=|≈|≤|≥|\b(R2|p-value|alpha|beta|weight|threshold|index|score|ratio)\b|"
    r"公式|方程|回归|系数|权重|阈值|指标|参数|样本量|敏感性)",
    re.IGNORECASE,
)

INTERNAL_TRACE_RE = re.compile(
    r"(/Users/|\\Users\\|workspace|checkpoint|task packet|source coverage|"
    r"\b[a-zA-Z0-9_-]+\.py\b|\b[a-zA-Z0-9_-]+\.(csv|xlsx|json|md)\b|"
    r"scripts?/|脚本|命令|工作区|当前材料包|本轮生成|任务包)",
    re.IGNORECASE,
)


def read_docx_parts(path: Path) -> tuple[str, list[str]]:
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        xml_parts = []
        for name in names:
            if name.startswith("word/") and name.endswith(".xml"):
                xml_parts.append(archive.read(name).decode("utf-8", errors="ignore"))
    return "\n".join(xml_parts), names


def extract_text(xml: str) -> str:
    text = re.sub(r"<[^>]+>", " ", xml)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def first_matches(pattern: re.Pattern[str], text: str, limit: int = 5) -> list[str]:
    matches = []
    for match in pattern.finditer(text):
        snippet = text[max(0, match.start() - 35) : match.end() + 35]
        matches.append(snippet.strip())
        if len(matches) >= limit:
            break
    return matches


def inspect_docx(path: Path) -> tuple[str, list[str]]:
    if not path.exists():
        return f"{path}: missing", [f"{path}: file does not exist"]
    if path.suffix.lower() != ".docx":
        return f"{path}: skipped", [f"{path}: expected a .docx file"]

    try:
        xml, names = read_docx_parts(path)
    except (zipfile.BadZipFile, OSError) as exc:
        return f"{path}: unreadable", [f"{path}: cannot read DOCX package: {exc}"]

    text = extract_text(xml)
    office_math = len(re.findall(r"<m:oMath(?:\s|>)", xml))
    office_math_para = len(re.findall(r"<m:oMathPara(?:\s|>)", xml))
    tables = len(re.findall(r"<w:tbl(?:\s|>)", xml))
    drawings = len(re.findall(r"<w:drawing(?:\s|>)", xml))
    media = len([name for name in names if name.startswith("word/media/")])
    field_refs = len(re.findall(r"<w:fldChar(?:\s|>)", xml))
    formula_hits = len(FORMULA_LIKE_RE.findall(text))
    internal_hits = first_matches(INTERNAL_TRACE_RE, text)

    summary = (
        f"{path}: oMath={office_math} oMathPara={office_math_para} tables={tables} "
        f"drawings={drawings} media={media} field_refs={field_refs} "
        f"formula_like_hits={formula_hits} internal_trace_hits={len(internal_hits)}"
    )

    warnings: list[str] = []
    if formula_hits >= 3 and office_math == 0 and office_math_para == 0:
        warnings.append(
            f"{path}: formula-like thesis text found but no Word Office Math objects detected"
        )
    if internal_hits:
        warnings.append(
            f"{path}: possible internal trace residue: " + " | ".join(internal_hits)
        )
    if tables == 0 and re.search(r"表\s*\d|表[一二三四五六七八九十]", text):
        warnings.append(f"{path}: table references found but no Word table objects detected")
    if media == 0 and re.search(r"图\s*\d|图[一二三四五六七八九十]", text):
        warnings.append(f"{path}: figure references found but no embedded media files detected")

    return summary, warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Smoke-check thesis DOCX exports for equations, tables, figures, and internal residue."
    )
    parser.add_argument("docx", nargs="+", type=Path, help="DOCX files to inspect")
    parser.add_argument(
        "--allow-warnings",
        action="store_true",
        help="Print warnings but exit zero; useful for exploratory audits.",
    )
    args = parser.parse_args()

    all_warnings: list[str] = []
    for path in args.docx:
        summary, warnings = inspect_docx(path)
        print(summary)
        all_warnings.extend(warnings)

    for warning in all_warnings:
        print(f"WARNING: {warning}")

    if all_warnings and not args.allow_warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
