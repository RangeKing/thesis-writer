#!/usr/bin/env python3
"""Detect high-confidence process/feedback narration in thesis-facing text.

The gate intentionally targets wording that describes how a manuscript was
requested, sourced, or edited. It does not treat every scientific limitation as
an error: a self-contained evidence boundary can still belong in a thesis.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from xml.etree import ElementTree


WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


@dataclass(frozen=True)
class SurfaceRule:
    code: str
    pattern: re.Pattern[str]
    reason: str


@dataclass(frozen=True)
class SurfaceHit:
    severity: str
    code: str
    reason: str
    match: str
    snippet: str


RULES = (
    SurfaceRule(
        "OUTLINE_REQUIREMENT_NARRATION",
        re.compile(
            r"(?:大纲|提纲|目录|任务(?:包)?|写作要求|模板)(?:中|里|已)?(?:明确)?"
            r"要求(?:登记|填写|补充|补录|写入|加入|说明|交代|列出)|"
            r"\b(?:outline|task|template)\s+(?:requires?|asks?)\s+(?:us\s+)?to\b",
            re.IGNORECASE,
        ),
        "The manuscript narrates an outline/task/template instruction.",
    ),
    SurfaceRule(
        "SOURCE_GAP_NARRATION",
        re.compile(
            r"(?:(?:核心|支撑|所给|提供的|作者(?:本人)?的|原)(?:小)?论文|原文|附件|材料包)"
            r"(?:中|里)?(?:没有|并未|未)(?:报告|提供|给出|记录|测量|包含|说明)|"
            r"\b(?:source|core|supplied|original)\s+paper\s+(?:does\s+not|did\s+not|doesn't|didn't)\s+"
            r"(?:report|provide|measure|include)\b",
            re.IGNORECASE,
        ),
        "The manuscript narrates what an internally identified source failed to provide.",
    ),
    SurfaceRule(
        "EDITORIAL_OMISSION_NARRATION",
        re.compile(
            r"(?:本章|本节|正文)(?:中)?(?:因此|据此|暂)?(?:不|未)"
            r"(?:补录|补写|写入|填入|填写|添加|采用|列入)"
            r"(?:名义|手册|经验|推荐|数据库)?|"
            r"\b(?:this\s+chapter|the\s+manuscript)\s+(?:therefore\s+)?(?:does\s+not|will\s+not)\s+"
            r"(?:fill\s+in|insert|add|record)\b",
            re.IGNORECASE,
        ),
        "The manuscript explains an editorial decision not to insert content.",
    ),
    SurfaceRule(
        "EVIDENCE_SUBSTITUTION_RATIONALE",
        re.compile(
            r"为避免(?:将|把)[^。！？\n]{0,60}(?:材料手册|手册值|数据库值|文献值|名义值)"
            r"[^。！？\n]{0,60}(?:当作|视为|冒充)[^。！？\n]{0,40}"
            r"(?:本批|本研究|当前)(?:样品|试样|实验|数据)(?:的)?证据",
            re.IGNORECASE,
        ),
        "The manuscript contains the rationale for rejecting an evidence substitute, which belongs in feedback/audit.",
    ),
    SurfaceRule(
        "AUTHOR_ACTION_REQUEST",
        re.compile(
            r"(?:需要|请|建议)(?:由)?(?:作者|用户)(?:进一步)?(?:补充|确认|提供|核对|测量|检索)|"
            r"\b(?:the\s+author|the\s+user)\s+(?:should|needs?\s+to|must)\s+"
            r"(?:provide|confirm|measure|check|supply)\b",
            re.IGNORECASE,
        ),
        "The manuscript contains an action request to the author/user.",
    ),
)


def compact_snippet(text: str, start: int, end: int, radius: int = 90) -> str:
    left_boundary = text.rfind("\n\n", 0, start)
    right_boundary = text.find("\n\n", end)
    left = max(0, start - radius) if left_boundary == -1 else left_boundary + 2
    right = min(len(text), end + radius) if right_boundary == -1 else right_boundary
    return re.sub(r"\s+", " ", text[left:right]).strip()


def find_surface_traces(text: str, limit: int = 20) -> list[dict[str, str]]:
    hits: list[SurfaceHit] = []
    seen: set[tuple[str, str]] = set()
    for rule in RULES:
        for match in rule.pattern.finditer(text):
            snippet = compact_snippet(text, match.start(), match.end())
            key = (rule.code, snippet)
            if key in seen:
                continue
            seen.add(key)
            hits.append(
                SurfaceHit(
                    severity="T0",
                    code=rule.code,
                    reason=rule.reason,
                    match=re.sub(r"\s+", " ", match.group(0)).strip(),
                    snippet=snippet,
                )
            )
            if len(hits) >= limit:
                return [asdict(hit) for hit in hits]
    return [asdict(hit) for hit in hits]


def extract_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        document_xml = archive.read("word/document.xml")
    root = ElementTree.fromstring(document_xml)
    paragraphs: list[str] = []
    for paragraph in root.iter(f"{{{WORD_NS}}}p"):
        value = "".join(node.text or "" for node in paragraph.iter(f"{{{WORD_NS}}}t"))
        if value:
            paragraphs.append(value)
    return "\n\n".join(paragraphs)


def read_artifact(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return extract_docx(path)
    if path.suffix.lower() in {".md", ".txt"}:
        return path.read_text(encoding="utf-8")
    raise ValueError("supported input types are .docx, .md, and .txt")


def run_self_test() -> int:
    incident = (
        "大纲要求登记颗粒表面能，但核心论文没有报告三类颗粒在硅油中的表面能、"
        "Hamaker 常数或接触角测量。为避免把材料手册值当作本批样品证据，"
        "本章不补录名义表面能。"
    )
    codes = {hit["code"] for hit in find_surface_traces(incident)}
    required = {
        "OUTLINE_REQUIREMENT_NARRATION",
        "SOURCE_GAP_NARRATION",
        "EDITORIAL_OMISSION_NARRATION",
        "EVIDENCE_SUBSTITUTION_RATIONALE",
    }
    if not required.issubset(codes):
        print(f"self-test missed incident rules: {sorted(required - codes)}", file=sys.stderr)
        return 1

    legitimate_boundary = (
        "本研究未对三类颗粒的界面参数进行独立测量，因此现有结果仅支持讨论"
        "材料—液相—表面状态的复合效应，不能识别单一表面能参数的独立贡献。"
    )
    if find_surface_traces(legitimate_boundary):
        print("self-test incorrectly blocked a self-contained scientific limitation", file=sys.stderr)
        return 1

    print("thesis surface gate self-test passed")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.self_test:
        return run_self_test()
    if args.input is None:
        raise SystemExit("input is required unless --self-test is used")
    try:
        text = read_artifact(args.input)
    except (OSError, ValueError, zipfile.BadZipFile, ElementTree.ParseError) as exc:
        print(f"surface gate error: {exc}", file=sys.stderr)
        return 2
    hits = find_surface_traces(text)
    result = {
        "status": "blocked" if hits else "pass",
        "severity": "T0" if hits else None,
        "input": str(args.input),
        "hit_count": len(hits),
        "hits": hits,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"status={result['status']} thesis_surface_hits={len(hits)}")
        for hit in hits:
            print(f"BLOCK: {hit['code']} match={hit['match']} snippet={hit['snippet']}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
