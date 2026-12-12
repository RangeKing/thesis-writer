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

import thesis_consistency_check as tcc


def _write_minimal_docx(path: Path, paragraphs: list[str]) -> None:
    ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    body = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paragraphs)
    xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{ns}"><w:body>{body}</w:body></w:document>'
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("word/document.xml", xml)


class ThesisConsistencyCheckTests(unittest.TestCase):
    def test_detects_chinese_self_reference_precision_and_unit_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p1 = Path(tmp) / "ch1.md"
            p2 = Path(tmp) / "ch4.md"
            p1.write_text(
                "## 1.1 引言\n"
                "本文构建了预测模型，实验距离设为2000m，摘要报告准确率为91.5%。\n",
                encoding="utf-8",
            )
            p2.write_text(
                "## 4.2 对比结果\n"
                "本研究在2 km工况下测得准确率为91.50%，且标准差SD为1.2，另有s.d.说明。\n",
                encoding="utf-8",
            )
            findings = tcc.run_checks([p1, p2], dict(tcc.DEFAULT_TERM_GROUPS))
            codes = [item.code for item in findings]
            self.assertIn("TERM_DRIFT", codes)
            self.assertIn("PRECISION_DRIFT", codes)
            self.assertIn("UNIT_DRIFT", codes)

    def test_ignores_section_numbers_dates_citations_and_fences(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "thesis.md"
            p.write_text(
                "## 3.2 结果分析\n"
                "本文献综述不触发自指漂移；本文基于2025年6月1日样本分析，见图3-1、表3.2与式(3-1) [1-3]。\n"
                "```python\n"
                "val = 12.500\n"
                "# 本研究 12.5 500 ms\n"
                "```\n"
                "本文在3.2.1节报告均值为12.50%，浓度为5 mM，电导为5 S。\n",
                encoding="utf-8",
            )
            findings = tcc.run_checks([p], dict(tcc.DEFAULT_TERM_GROUPS))
            self.assertEqual(findings, [])

    def test_supports_latex_comments_and_docx_input(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tex = Path(tmp) / "ch.tex"
            tex.write_text(
                "% 本研究 15.5\n"
                "本文在 $500\\,\\mathrm{ms}$ 与 $0.5\\,\\mathrm{s}$ 下测得15.50\\%。\n",
                encoding="utf-8",
            )
            tex_findings = tcc.run_checks([tex], dict(tcc.DEFAULT_TERM_GROUPS))
            self.assertEqual([f.code for f in tex_findings], ["UNIT_DRIFT"])

            docx = Path(tmp) / "final.docx"
            _write_minimal_docx(
                docx,
                [
                    "本文报告回归提升14.2%，使用PINN方法。",
                    "本论文在结论中写为提升14.20%，使用PINNs模型。",
                ],
            )
            groups = dict(tcc.DEFAULT_TERM_GROUPS)
            groups["method"] = ("PINN", "PINNs")
            docx_findings = tcc.run_checks([docx], groups)
            codes = {f.code for f in docx_findings}
            self.assertEqual(codes, {"TERM_DRIFT", "PRECISION_DRIFT"})

    def test_cli_json_and_fail_on_findings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.md"
            p.write_text("本文采用置信区间，后文改称预测区间。\n", encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/thesis_consistency_check.py"),
                    str(p),
                    "--json",
                    "--fail-on-findings",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload[0]["code"], "TERM_DRIFT")


if __name__ == "__main__":
    unittest.main()
