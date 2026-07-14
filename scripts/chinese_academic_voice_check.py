#!/usr/bin/env python3
"""Heuristic checks for formulaic Chinese academic prose.

This is a revision aid, not an AI-text detector. It reports passages that merit
human review and never estimates authorship or a probability of AI generation.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from xml.etree import ElementTree


SEQUENCE_MARKERS = ("首先", "其次", "再次", "此外", "最后", "综上", "总而言之")

PATTERN_GROUPS: dict[str, tuple[str, tuple[str, ...]]] = {
    "generic_background": (
        "万能背景开头",
        (
            r"随着.{0,18}(?:快速|不断|持续)?发展",
            r"在.{0,18}(?:背景|时代)下",
        ),
    ),
    "generic_significance": (
        "空泛意义或自动升华",
        (
            r"具有(?:十分|非常|重要的|重大的)?(?:理论|现实|实践|社会)?意义",
            r"奠定(?:了)?(?:坚实|良好|重要)?基础",
            r"提供(?:了)?(?:有益|重要|有价值的)?参考",
            r"具有(?:十分|非常|重要的|重大)?价值",
        ),
    ),
    "unsupported_certainty": (
        "无主体的确定性判断",
        (
            r"不难发现",
            r"显而易见",
            r"毋庸置疑",
            r"众所周知",
            r"由此可见",
        ),
    ),
    "inflated_effect": (
        "可能缺少对象、量级或条件的效果词",
        (
            r"(?:有效|全面|充分|显著)(?:提升|促进|增强|保障|推动)",
            r"发挥(?:了)?(?:十分|非常|极其|重要的|关键的)?作用",
        ),
    ),
}

EVIDENCE_CLAIM = re.compile(r"(?:显著|导致|促进|提升|降低|影响|相关|因果|证明)")
EVIDENCE_SIGNAL = re.compile(
    r"(?:\d|图\s*\d|表\s*\d|模型|系数|置信区间|显著性|访谈|案例|文献|研究发现|结果显示|材料表明|\[[0-9]+\]|（[^）]*(?:19|20)\d{2}[^）]*）)"
)
SENTENCE_SPLIT = re.compile(r"(?<=[。！？；])")
WHITESPACE = re.compile(r"\s+")


@dataclass(frozen=True)
class Finding:
    rule: str
    label: str
    paragraph: int
    excerpt: str
    advice: str


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    root = ElementTree.fromstring(xml)
    namespace = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    paragraphs: list[str] = []
    for paragraph in root.iter(f"{namespace}p"):
        text = "".join(node.text or "" for node in paragraph.iter(f"{namespace}t"))
        if text.strip():
            paragraphs.append(text.strip())
    return "\n".join(paragraphs)


def read_input(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return read_docx(path)
    return path.read_text(encoding="utf-8")


def paragraphs_from(text: str) -> list[str]:
    blocks = [WHITESPACE.sub(" ", item).strip() for item in re.split(r"\n\s*\n|\n", text)]
    return [item for item in blocks if item]


def excerpt(text: str, limit: int = 88) -> str:
    clean = WHITESPACE.sub(" ", text).strip()
    return clean if len(clean) <= limit else f"{clean[:limit]}…"


def add_pattern_findings(paragraphs: list[str], findings: list[Finding]) -> None:
    for number, paragraph in enumerate(paragraphs, start=1):
        for rule, (label, patterns) in PATTERN_GROUPS.items():
            matches = [match.group(0) for pattern in patterns for match in re.finditer(pattern, paragraph)]
            if not matches:
                continue
            findings.append(
                Finding(
                    rule=rule,
                    label=label,
                    paragraph=number,
                    excerpt=excerpt(paragraph),
                    advice="检查该表达是否承载具体论断、证据或边界；若没有，用本段真实信息替换。",
                )
            )


def add_sequence_findings(paragraphs: list[str], findings: list[Finding]) -> None:
    for number, paragraph in enumerate(paragraphs, start=1):
        present = [marker for marker in SEQUENCE_MARKERS if marker in paragraph]
        if len(present) < 3:
            continue
        findings.append(
            Finding(
                rule="mechanical_sequence",
                label="连接词可能替代了真实逻辑",
                paragraph=number,
                excerpt=excerpt(paragraph),
                advice=f"本段同时出现 {', '.join(present)}；逐项判断因果、对比、限定或递进关系，删除无功能标记。",
            )
        )


def add_evidence_findings(paragraphs: list[str], findings: list[Finding]) -> None:
    for number, paragraph in enumerate(paragraphs, start=1):
        if not EVIDENCE_CLAIM.search(paragraph) or EVIDENCE_SIGNAL.search(paragraph):
            continue
        findings.append(
            Finding(
                rule="claim_without_local_evidence_signal",
                label="强判断附近未见证据指向",
                paragraph=number,
                excerpt=excerpt(paragraph),
                advice="人工核对该判断能否指向数据、图表、案例、访谈、文献或透明推导；跨段证据存在时可忽略。",
            )
        )


def normalized_opening(paragraph: str, length: int = 12) -> str:
    value = re.sub(r"[\s\d一二三四五六七八九十、，。；：:()（）\[\]]", "", paragraph)
    return value[:length]


def add_repetition_findings(paragraphs: list[str], findings: list[Finding]) -> None:
    openings = [normalized_opening(paragraph) for paragraph in paragraphs]
    counts = Counter(opening for opening in openings if len(opening) >= 6)
    repeated = {opening for opening, count in counts.items() if count >= 3}
    for number, (paragraph, opening) in enumerate(zip(paragraphs, openings), start=1):
        if opening not in repeated:
            continue
        findings.append(
            Finding(
                rule="repeated_paragraph_opening",
                label="段落开头重复",
                paragraph=number,
                excerpt=excerpt(paragraph),
                advice=f"至少 3 段以近似的“{opening}”开头；检查是否套用同一段落模板或重复同一论证动作。",
            )
        )


def add_sentence_findings(paragraphs: list[str], findings: list[Finding]) -> None:
    for number, paragraph in enumerate(paragraphs, start=1):
        sentences = [item.strip() for item in SENTENCE_SPLIT.split(paragraph) if item.strip()]
        for sentence in sentences:
            chinese_length = len(re.sub(r"\s", "", sentence))
            commas = sentence.count("，") + sentence.count(",")
            if chinese_length < 90 or commas < 5:
                continue
            findings.append(
                Finding(
                    rule="dense_long_sentence",
                    label="长句信息过密",
                    paragraph=number,
                    excerpt=excerpt(sentence),
                    advice="检查并列条件、主结论和边界能否分句；定义或公式说明确需长句时可保留。",
                )
            )


def analyze(text: str) -> dict[str, object]:
    paragraphs = paragraphs_from(text)
    findings: list[Finding] = []
    add_pattern_findings(paragraphs, findings)
    add_sequence_findings(paragraphs, findings)
    add_evidence_findings(paragraphs, findings)
    add_repetition_findings(paragraphs, findings)
    add_sentence_findings(paragraphs, findings)
    findings.sort(key=lambda item: (item.paragraph, item.rule))
    return {
        "notice": "This is a heuristic revision aid, not an AI-text detector or authorship judgment.",
        "paragraphs_checked": len(paragraphs),
        "characters_checked": len(re.sub(r"\s", "", text)),
        "finding_count": len(findings),
        "rule_counts": dict(Counter(item.rule for item in findings)),
        "findings": [asdict(item) for item in findings],
    }


def print_text_report(report: dict[str, object]) -> None:
    print("中文学术表达启发式检查（不是 AI 文本检测器）")
    print(
        f"检查 {report['paragraphs_checked']} 段、{report['characters_checked']} 字符；"
        f"发现 {report['finding_count']} 个需人工复核项。"
    )
    for item in report["findings"]:  # type: ignore[index]
        print(f"- 第 {item['paragraph']} 段｜{item['label']}｜{item['excerpt']}")
        print(f"  建议：{item['advice']}")


def self_test() -> None:
    sample = (
        "随着数字经济的快速发展，平台治理具有重要意义。首先要完善制度，其次要加强监管，此外要优化服务，最后形成合力。\n\n"
        "结果表明，该举措显著促进了企业发展，并为相关实践提供重要参考。"
    )
    report = analyze(sample)
    rules = set(report["rule_counts"])  # type: ignore[arg-type]
    required = {
        "generic_background",
        "generic_significance",
        "mechanical_sequence",
        "claim_without_local_evidence_signal",
    }
    missing = required - rules
    if missing:
        raise AssertionError(f"self-test missing expected rules: {sorted(missing)}")
    print("Self-test passed.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, help="UTF-8 text/Markdown or DOCX file")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of a text report")
    parser.add_argument("--strict", action="store_true", help="return exit code 2 when findings exist")
    parser.add_argument("--self-test", action="store_true", help="run embedded checks")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.self_test:
        self_test()
        return
    if args.path is None:
        raise SystemExit("a text/Markdown/DOCX path is required unless --self-test is used")
    try:
        text = read_input(args.path)
    except (OSError, KeyError, zipfile.BadZipFile, ElementTree.ParseError) as exc:
        raise SystemExit(f"could not read {args.path}: {exc}") from exc
    report = analyze(text)
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        print_text_report(report)
    if args.strict and report["finding_count"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
