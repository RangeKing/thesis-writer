from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import thesis_milestone_check as tmc


def _write_minimal_docx(path: Path, paragraphs: list[str]) -> None:
    ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    body = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paragraphs)
    xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{ns}"><w:body>{body}</w:body></w:document>'
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("word/document.xml", xml)


class ThesisMilestoneCheckTests(unittest.TestCase):
    def test_proposal_allows_preliminary_work_but_flags_completion_overclaim(self) -> None:
        prelim_ok = (
            "# 开题报告\n"
            "## 一、选题背景与研究意义\n背景。\n"
            "## 二、国内外研究现状\n综述。\n"
            "## 三、研究内容与拟解决的关键问题\n拟研究算法。\n"
            "## 四、研究方案与技术路线\n拟采用仿真建模与消融实验。\n"
            "## 五、前期研究基础与可行性分析\n预实验已初步验证流程可行，并拟定备用方案。\n"
            "## 六、预期成果与创新点\n预期改进精度。\n"
            "## 七、进度安排\n分阶段实施。\n"
        )
        self.assertEqual(tmc.check_proposal(prelim_ok), [])

        overclaim = prelim_ok.replace(
            "## 四、研究方案与技术路线\n拟采用仿真建模与消融实验。\n",
            "## 四、研究方案与技术路线\n拟采用仿真建模。本文已圆满完成全部实验，最终实验结果表明方案显著优于基线。\n",
        )
        codes = {f.code for f in tmc.check_proposal(overclaim)}
        self.assertIn("PROPOSAL_COMPLETION_OVERCLAIM", codes)

    def test_proposal_flags_pseudo_method_missing_ethics_and_surface_leak(self) -> None:
        text = (
            "## 研究方法\n通过查阅文献法和归纳总结法研究临床患者队列。\n"
            "大纲要求登记样本量，但核心论文没有报告具体参数，本章因此不补录。\n"
        )
        codes = {f.code for f in tmc.check_proposal(text)}
        self.assertIn("PROPOSAL_PSEUDO_METHOD", codes)
        self.assertIn("PROPOSAL_ETHICS_CHECK", codes)
        self.assertIn("PROPOSAL_SURFACE_LEAK", codes)

    def test_midterm_flags_hollow_remedy_unfiled_pivot_and_placeholders_in_docx(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            docx = Path(tmp) / "midterm.docx"
            _write_minimal_docx(
                docx,
                [
                    "一、开题目标回顾与原定计划对照",
                    "二、已完成研究工作与阶段性成果：初步收集数据[需作者补充]。",
                    "三、存在困难与解决方案：原方案不可行，已更换题目。后续将努力克服困难，加强学习。",
                    "四、下一步工作计划与时间安排：按期完成答辩。",
                ],
            )
            findings = tmc.check_midterm(tmc.read_text(docx))
            codes = {f.code for f in findings}
            self.assertIn("MIDTERM_HOLLOW_REMEDY", codes)
            self.assertIn("MIDTERM_UNFILED_TOPIC_CHANGE", codes)
            self.assertIn("MIDTERM_PENDING_PLACEHOLDERS", codes)

    def test_midterm_accepts_filed_topic_change_and_concrete_remedy(self) -> None:
        text = (
            "# 中期进展报告\n"
            "## 一、开题目标回顾与原定计划对照\n"
            "原方案不可行，经导师同意已提交《选题变更申请表》报备学院，转向新方向并取得预研数据。\n"
            "## 二、已完成研究工作与阶段性成果\n已完成核心算法实现与两组对比实验。\n"
            "## 三、存在困难与解决方案\n数据缺口较大，拟在第9周前通过补充公开数据集并调整抽样参数解决。\n"
            "## 四、下一步工作计划与时间安排\n第10-14周完成初稿并预留查重与盲审时间。\n"
        )
        self.assertEqual(tmc.check_midterm(text), [])

    def test_cli_json_and_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad_midterm.md"
            p.write_text("原方案失败，已更换题目。\n", encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/thesis_milestone_check.py"),
                    "--mode",
                    "midterm",
                    str(p),
                    "--json",
                    "--fail-on-errors",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertTrue(any(item["code"] == "MIDTERM_UNFILED_TOPIC_CHANGE" for item in payload))


if __name__ == "__main__":
    unittest.main()
