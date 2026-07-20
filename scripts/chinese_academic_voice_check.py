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
SUMMARY_END_RE = re.compile(
    r"(?:这表明|因此|由此可见|综上所述|为本文(?:的)?(?:研究)?提供|"
    r"为本文奠定|具有(?:重要)?(?:理论|现实|实践)?意义|仍需(?:开展)?进一步研究)"
    r"[^。！？]{0,24}[。！？]?\s*$"
)
THESIS_LINK_RE = re.compile(
    r"(?:为(?:本文|本研究|本论文)(?:的)?(?:研究)?(?:提供|奠定)|"
    r"(?:本文|本研究|本论文)(?:据此|基于|将|拟|针对|开展|采用|构建|研究))"
)
GENERIC_OPENING_RE = re.compile(
    r"^(?:从.{0,20}(?:来看|出发)|在.{0,20}(?:方面|背景下)|就.{0,20}而言|"
    r"值得注意的是|需要指出的是|已有研究|相关研究|研究表明)"
)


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

        short_run = 0
        for sentence in sentences:
            sentence_length = len(re.sub(r"[\s。！？；]", "", sentence))
            if 0 < sentence_length <= 18:
                short_run += 1
                if short_run >= 3:
                    findings.append(
                        Finding(
                            rule="fragmented_short_sentence_run",
                            label="连续短句可能拆散完整论证",
                            paragraph=number,
                            excerpt=excerpt(paragraph),
                            advice="检查这些短句是否各有独立信息价值；若只是把一个因果、比较或条件关系拆开，应恢复完整层次。",
                        )
                    )
                    break
            else:
                short_run = 0


def opening_pattern(paragraph: str) -> str:
    paragraph = paragraph.strip()
    if GENERIC_OPENING_RE.search(paragraph):
        return "generic_frame"
    if re.match(r"^(?:[^。！？]{0,28})(?:指出|发现|认为|提出|显示|表明)", paragraph):
        return "study_report"
    if re.match(r"^(?:然而|但是|与此不同|相较之下|相比之下)", paragraph):
        return "contrast"
    if re.match(r"^(?:\d{4}年|20\d{2}年|19\d{2}年|早期|随后|近年来)", paragraph):
        return "chronology"
    return "other"


def add_paragraph_shape_findings(paragraphs: list[str], findings: list[Finding]) -> None:
    if len(paragraphs) < 3:
        return

    opening_patterns = [opening_pattern(paragraph) for paragraph in paragraphs]
    for start in range(len(paragraphs) - 2):
        window = opening_patterns[start : start + 3]
        if window[0] != "other" and len(set(window)) == 1:
            findings.append(
                Finding(
                    rule="repeated_opening_pattern_run",
                    label="连续段落采用同类开头",
                    paragraph=start + 1,
                    excerpt=excerpt(" / ".join(paragraphs[start : start + 3])),
                    advice=f"连续 3 段均以 {window[0]} 方式进入；先核对段落功能和信息顺序，只有内容关系确实相同才保留。",
                )
            )
            break

    summary_flags = [bool(SUMMARY_END_RE.search(paragraph)) for paragraph in paragraphs]
    for start in range(len(paragraphs) - 2):
        if all(summary_flags[start : start + 3]):
            findings.append(
                Finding(
                    rule="repeated_summary_closure_run",
                    label="连续段落都以总结或升华收束",
                    paragraph=start + 1,
                    excerpt=excerpt(" / ".join(paragraphs[start : start + 3])),
                    advice="普通段可以自然结束在证据、差异、条件或未解问题；把综合结论集中到真正需要总结的位置。",
                )
            )
            break

    thesis_link_indexes = [
        index for index, paragraph in enumerate(paragraphs) if THESIS_LINK_RE.search(paragraph)
    ]
    if len(thesis_link_indexes) >= 2:
        adjacent = any(
            right - left <= 2 for left, right in zip(thesis_link_indexes, thesis_link_indexes[1:])
        )
        if adjacent:
            first = thesis_link_indexes[0]
            findings.append(
                Finding(
                    rule="repeated_thesis_linking",
                    label="相邻段落反复联系本文",
                    paragraph=first + 1,
                    excerpt=excerpt(paragraphs[first]),
                    advice="研究现状普通段先完成文献比较；已有成果、尚存问题与本文切入点应在小节末集中说明。",
                )
            )

    sentence_counts = [
        len([item for item in SENTENCE_SPLIT.split(paragraph) if item.strip()])
        for paragraph in paragraphs
    ]
    lengths = [len(re.sub(r"\s", "", paragraph)) for paragraph in paragraphs]
    for start in range(len(paragraphs) - 2):
        count_window = sentence_counts[start : start + 3]
        length_window = lengths[start : start + 3]
        mean_length = sum(length_window) / 3
        if (
            len(set(count_window)) == 1
            and mean_length >= 40
            and (max(length_window) - min(length_window)) / mean_length <= 0.12
        ):
            findings.append(
                Finding(
                    rule="uniform_paragraph_shape_run",
                    label="连续段落长度与句数机械一致",
                    paragraph=start + 1,
                    excerpt=excerpt(" / ".join(paragraphs[start : start + 3])),
                    advice="检查是否把不同论证功能压进同一模板；优先调整段落功能、证据顺序和段间关系，而不是随机增删句子。",
                )
            )
            break


def analyze(text: str) -> dict[str, object]:
    paragraphs = paragraphs_from(text)
    findings: list[Finding] = []
    add_pattern_findings(paragraphs, findings)
    add_sequence_findings(paragraphs, findings)
    add_evidence_findings(paragraphs, findings)
    add_repetition_findings(paragraphs, findings)
    add_sentence_findings(paragraphs, findings)
    add_paragraph_shape_findings(paragraphs, findings)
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
        "随着数字经济的快速发展，平台治理具有重要意义，并显著促进企业发展。首先要完善制度，其次要加强监管，此外要优化服务，最后形成合力。\n\n"
        "已有研究介绍了第一条路径，为本文提供了参考。\n\n"
        "已有研究介绍了第二条路径，因此为本文奠定了基础。\n\n"
        "已有研究介绍了第三条路径，由此可见仍需进一步研究。"
    )
    report = analyze(sample)
    rules = set(report["rule_counts"])  # type: ignore[arg-type]
    required = {
        "generic_background",
        "generic_significance",
        "mechanical_sequence",
        "claim_without_local_evidence_signal",
        "repeated_opening_pattern_run",
        "repeated_summary_closure_run",
        "repeated_thesis_linking",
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
