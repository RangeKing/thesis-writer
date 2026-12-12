#!/usr/bin/env python3
"""Check Chinese thesis proposal (开题报告) and midterm progress report (中期报告)
drafts (.md, .txt, .docx) for structural coverage, prospective/progress honesty,
ethics reminders, hollow remedies, unfiled topic changes, and surface leaks."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sys
import tempfile
from xml.etree import ElementTree
import zipfile

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import thesis_surface_gate as surface_gate

WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

PROPOSAL_SECTIONS: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    ("background", "选题背景与研究意义", re.compile(r"选题背景|研究背景|立题依据|选题缘起|研究意义")),
    ("literature", "国内外研究现状/文献综述", re.compile(r"国内外研究现状|文献综述|研究动态|学术史")),
    ("content", "研究内容与拟解决关键问题", re.compile(r"研究内容|拟解决.*问题|研究目标|写作大纲")),
    ("method", "研究方案/方法与技术路线", re.compile(r"研究方案|研究方法|技术路线|实验方案|临床方案")),
    ("feasibility", "可行性分析/预期成果与创新点", re.compile(r"可行性|预期成果|创新点|特色与创新|备用方案|Plan\s*B", re.I)),
    ("schedule", "进度安排/工作计划", re.compile(r"进度安排|工作计划|研究计划|时间安排")),
)

MIDTERM_SECTIONS: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    ("baseline", "开题目标回顾/原定计划对照", re.compile(r"开题目标|开题.*对照|原定计划|任务书|选题回顾")),
    ("progress", "已完成研究工作与阶段性成果", re.compile(r"已完成|阶段性成果|研究进展|进展情况")),
    ("problems", "存在困难与问题分析", re.compile(r"存在.{0,4}(?:问题|困难)|主要困难|困难与|技术瓶颈|不足|滞后原因")),
    ("next_plan", "下一步工作计划与补救方案", re.compile(r"下一步|后续计划|后期安排|补救方案|纠偏|解决方案")),
    ("schedule", "剩余时间安排与按期完成保障", re.compile(r"时间安排|进度安排|按期完成|时间段|盲审|答辩")),
)

PRELIM_ANCHOR_RE = re.compile(r"预实验|预调研|前期研究基础|前期基础|初步测试|小样本|已有基础|此前研究")
COMPLETION_OVERCLAIM_RE = re.compile(
    r"(?:本文|本研究|本论文)(?:已|已经)(?:圆满|全面|彻底|系统)?(?:完成全部|验证全部|证实|解决了全部)|"
    r"最终(?:实验|实证|仿真)?结果(?:充分)?表明[^。\n]{0,40}(?:显著优于|全面超越|完全成立)|"
    r"本研究最终得出(?:如下|以下)结论"
)

PSEUDO_METHOD_RE = re.compile(r"查阅文献|文献查阅法|阅读文献|归纳总结法|总结归纳|撰写大纲|撰写论文|资料整理")
CONCRETE_METHOD_RE = re.compile(
    r"实验|仿真|数值模拟|建模|模型|回归|问卷|访谈|田野|案例分析|随机对照|算法|统计检验|计量|"
    r"有限元|临床试验|临床研究|队列研究|病例对照|文本分析|史料|语料|对比试验|消融|系统设计|架构|机器学习|深度学习|优化求解|"
    r"PCR|Western|测序|抽样|实测|工程改造"
)

ETHICS_TRIGGER_RE = re.compile(
    r"临床试验|临床研究|患者|受试者|人体标本|人体样本|实验动物|小鼠|大鼠|病例|未成年人|弱势群体|深度访谈"
)
ETHICS_MENTION_RE = re.compile(r"伦理|IRB|IACUC|知情同意|匿名|隐私保护|3R", re.I)

HOLLOW_REMEDY_RE = re.compile(
    r"(?:通过)?(?:努力克服|加强学习|认真学习|多看文献|认真修改|加快进度|克服困难|争取按时完成)"
)
CONCRETE_REMEDY_ACTION_RE = re.compile(
    r"调整|替换|改用|缩减|裁剪|补充|重测|增加样本|对照组|备用方案|Plan\s*B|第\s*\d+\s*周|\d+\s*月|模型|参数|实验|数据|算法|代码",
    re.I,
)

TOPIC_CHANGE_RE = re.compile(
    r"更换题目|换题|变更课题|方向大改|推翻原开题|原方案(?:不可行|走不通|失败)|实质性变更|大幅调整(?:研究)?方向"
)
CHANGE_FILING_RE = re.compile(
    r"变更申请|重新开题|报备|审批|导师同意|导师指导|学院批准|教务|手续"
)

PLACEHOLDER_RE = re.compile(r"\[需作者补充\]|\[待确认\]|AUTHOR_INPUT_NEEDED")


@dataclass(frozen=True)
class MilestoneFinding:
    severity: str
    code: str
    message: str
    evidence: tuple[str, ...] = ()


def read_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        lines: list[str] = []
        with zipfile.ZipFile(path) as archive:
            xml_bytes = archive.read("word/document.xml")
        root = ElementTree.fromstring(xml_bytes)
        p_tag = f"{{{WORD_NS}}}p"
        t_tag = f"{{{WORD_NS}}}t"
        for para in root.iter(p_tag):
            text = "".join(node.text for node in para.iter(t_tag) if node.text).strip()
            if text:
                lines.append(text)
        return "\n".join(lines)
    return path.read_text(encoding="utf-8", errors="replace")


def _extract_method_scope(text: str) -> str:
    """Return lines inside a research-method heading block, or the whole text if none."""
    lines = text.splitlines()
    captured: list[str] = []
    in_method = False
    heading_re = re.compile(r"^\s*(?:#{1,6}\s*|[一二三四五六七八九十]+[、.．]|\d+[.、]\s*)")
    method_heading_re = re.compile(r"研究方法|研究方案|技术路线")
    for raw in lines:
        stripped = raw.strip()
        if stripped and heading_re.match(stripped) and len(stripped) <= 30:
            if method_heading_re.search(stripped):
                in_method = True
                continue
            if in_method:
                break
        if in_method:
            captured.append(stripped)
    return "\n".join(captured) if captured else text


def check_proposal(text: str) -> list[MilestoneFinding]:
    findings: list[MilestoneFinding] = []

    missing = [label for _, label, pat in PROPOSAL_SECTIONS if not pat.search(text)]
    if missing:
        findings.append(
            MilestoneFinding(
                severity="warning",
                code="PROPOSAL_MISSING_SECTION",
                message=f"开题报告可能缺少常见板块：{'、'.join(missing)}",
            )
        )

    overclaim_hits: list[str] = []
    in_prelim_section = False
    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if re.match(r"^#{1,6}\s*|^[一二三四五六七八九十]+[、.．]", line):
            in_prelim_section = bool(PRELIM_ANCHOR_RE.search(line))
        if COMPLETION_OVERCLAIM_RE.search(line) and not in_prelim_section and not PRELIM_ANCHOR_RE.search(line):
            overclaim_hits.append(f"L{line_no}: {line[:80]}")
    if overclaim_hits:
        findings.append(
            MilestoneFinding(
                severity="error",
                code="PROPOSAL_COMPLETION_OVERCLAIM",
                message="开题报告中出现类似终稿的已完成/已证实表述，且未标明属于预实验或前期基础。",
                evidence=tuple(overclaim_hits[:5]),
            )
        )

    method_scope = _extract_method_scope(text)
    if PSEUDO_METHOD_RE.search(method_scope) and not CONCRETE_METHOD_RE.search(method_scope):
        findings.append(
            MilestoneFinding(
                severity="warning",
                code="PROPOSAL_PSEUDO_METHOD",
                message="检测到将“查阅文献/归纳总结/撰写大纲”等学习步骤写入方法，缺少具体可操作的研究或实验方法。",
            )
        )

    ethics_match = ETHICS_TRIGGER_RE.search(text)
    if ethics_match and not ETHICS_MENTION_RE.search(text):
        findings.append(
            MilestoneFinding(
                severity="warning",
                code="PROPOSAL_ETHICS_CHECK",
                message=(
                    f"文中涉及“{ethics_match.group(0)}”，但未见伦理审查（IRB/IACUC）、"
                    "知情同意或隐私匿名保护说明，请提前核查本校伦理前置要求。"
                ),
            )
        )

    surface_hits = surface_gate.find_surface_traces(text)
    if surface_hits:
        findings.append(
            MilestoneFinding(
                severity="error",
                code="PROPOSAL_SURFACE_LEAK",
                message=f"开题正文中检出 {len(surface_hits)} 处写作过程或任务反馈话术，需移出提交正文。",
                evidence=tuple(f"{h['code']}: {h['match']}" for h in surface_hits[:5]),
            )
        )

    return findings


def check_midterm(text: str) -> list[MilestoneFinding]:
    findings: list[MilestoneFinding] = []

    missing = [label for _, label, pat in MIDTERM_SECTIONS if not pat.search(text)]
    if missing:
        findings.append(
            MilestoneFinding(
                severity="warning",
                code="MIDTERM_MISSING_SECTION",
                message=f"中期报告可能缺少核心板块：{'、'.join(missing)}",
            )
        )

    hollow_hits: list[str] = []
    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if HOLLOW_REMEDY_RE.search(line) and not CONCRETE_REMEDY_ACTION_RE.search(line):
            hollow_hits.append(f"L{line_no}: {line[:80]}")
    if hollow_hits:
        findings.append(
            MilestoneFinding(
                severity="warning",
                code="MIDTERM_HOLLOW_REMEDY",
                message="问题对策中出现空泛表态（如“努力克服/加强学习/加快进度”），缺少具体技术、样本或时间补救动作。",
                evidence=tuple(hollow_hits[:5]),
            )
        )

    change_match = TOPIC_CHANGE_RE.search(text)
    if change_match and not CHANGE_FILING_RE.search(text):
        findings.append(
            MilestoneFinding(
                severity="error",
                code="MIDTERM_UNFILED_TOPIC_CHANGE",
                message=(
                    f"文中提及“{change_match.group(0)}”，但未交代变更申请审批、重新开题或导师/学院报备情况，"
                    "存在中期考核被判偏离原开题方向的风险。"
                ),
            )
        )

    placeholders = PLACEHOLDER_RE.findall(text)
    if placeholders:
        findings.append(
            MilestoneFinding(
                severity="warning",
                code="MIDTERM_PENDING_PLACEHOLDERS",
                message=f"文中仍保留 {len(placeholders)} 处待作者补充或待确认标记，提交前需补齐。",
            )
        )

    surface_hits = surface_gate.find_surface_traces(text)
    if surface_hits:
        findings.append(
            MilestoneFinding(
                severity="error",
                code="MIDTERM_SURFACE_LEAK",
                message=f"中期报告正文中检出 {len(surface_hits)} 处过程反馈或大纲叙述，需移出提交正文。",
                evidence=tuple(f"{h['code']}: {h['match']}" for h in surface_hits[:5]),
            )
        )

    return findings


def run_self_test() -> int:
    good_proposal = (
        "# 开题报告\n"
        "## 一、选题背景与研究意义\n阐述临床难题。\n"
        "## 二、国内外研究现状\n综述外部文献并指出研究空白。\n"
        "## 三、研究内容与拟解决的关键问题\n拟构建预测模型。\n"
        "## 四、研究方案与技术路线\n拟采用随机对照临床研究与统计检验，纳入120例患者并已申请医院伦理审查（IRB）与知情同意。\n"
        "## 五、前期研究基础与可行性分析\n预实验已初步验证检测流程，同时准备备用方案。\n"
        "## 六、预期成果与创新点\n预期提出改进方法。\n"
        "## 七、进度安排\n分四个阶段推进。\n"
    )
    if check_proposal(good_proposal):
        raise AssertionError(f"Expected clean proposal, got: {check_proposal(good_proposal)}")

    bad_proposal = (
        "# 开题报告\n"
        "## 一、研究方法\n主要采用查阅文献法和归纳总结法，招募临床患者样本。\n"
        "## 二、预期结论\n本文已圆满完成全部实验，最终实验结果表明新方法显著优于现有模型。\n"
    )
    bad_codes = {f.code for f in check_proposal(bad_proposal)}
    for code in ("PROPOSAL_COMPLETION_OVERCLAIM", "PROPOSAL_PSEUDO_METHOD", "PROPOSAL_ETHICS_CHECK"):
        if code not in bad_codes:
            raise AssertionError(f"Missing expected proposal finding {code}, got {bad_codes}")

    good_midterm = (
        "# 中期进展报告\n"
        "## 一、开题目标回顾与原定计划对照\n对照原定计划完成模块一。\n"
        "## 二、已完成研究工作与阶段性成果\n已完成200组仿真对比试验并完成第2章初稿。\n"
        "## 三、存在困难与解决方案\n样本噪声偏大，拟通过调整滤波参数并补充对照组实测解决。\n"
        "## 四、下一步工作计划与时间安排\n第10-14周完成第3章初稿并预留盲审修改时间。\n"
    )
    if check_midterm(good_midterm):
        raise AssertionError(f"Expected clean midterm, got: {check_midterm(good_midterm)}")

    bad_midterm = (
        "# 中期进展报告\n"
        "## 存在困难\n由于原方案不可行，已更换题目。后续我将努力克服困难、加强学习。\n"
    )
    mid_codes = {f.code for f in check_midterm(bad_midterm)}
    for code in ("MIDTERM_HOLLOW_REMEDY", "MIDTERM_UNFILED_TOPIC_CHANGE"):
        if code not in mid_codes:
            raise AssertionError(f"Missing expected midterm finding {code}, got {mid_codes}")

    with tempfile.TemporaryDirectory(prefix="thesis-milestone-selftest-") as tmp:
        p = Path(tmp) / "p.md"
        p.write_text(good_proposal, encoding="utf-8")
        if check_proposal(read_text(p)):
            raise AssertionError("File read self-test failed")

    print("Self-test passed!")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Check Chinese thesis proposal (开题报告) or midterm report (中期报告) drafts."
    )
    parser.add_argument("path", nargs="?", type=Path, help="Markdown, text, or DOCX file to check")
    parser.add_argument(
        "--mode",
        choices=("proposal", "midterm"),
        help="Check mode: proposal (开题报告) or midterm (中期报告)",
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")
    parser.add_argument("--fail-on-errors", action="store_true", help="Exit 1 when error findings occur")
    parser.add_argument("--fail-on-warnings", action="store_true", help="Exit 1 on any warning or error")
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-test")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.self_test:
        return run_self_test()
    if not args.path or not args.mode:
        raise SystemExit("Provide both a file path and --mode proposal|midterm, or pass --self-test.")

    text = read_text(args.path)
    findings = check_proposal(text) if args.mode == "proposal" else check_midterm(text)

    if args.as_json:
        print(json.dumps([asdict(item) for item in findings], ensure_ascii=False, indent=2))
    elif findings:
        for item in findings:
            print(f"[{item.severity.upper()}] {item.code}\t{item.message}")
            for ev in item.evidence:
                print(f"  {ev}")
    else:
        print(f"No {args.mode} issues found.")

    has_error = any(item.severity == "error" for item in findings)
    if (args.fail_on_warnings and findings) or (args.fail_on_errors and has_error):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
