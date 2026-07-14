#!/usr/bin/env python3
"""Lightweight validation for the thesis-writer skill package."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path


REQUIRED_FILES = [
    "SKILL.md",
    "manifest.json",
    "skill.config.json",
    "evals/evals.json",
    "trigger_eval_queries.json",
    "system/coordinator.md",
    "system/routing.md",
    "system/guardrails.md",
    "references/thesis-readiness-audits.md",
    "references/thesis-readiness-scorecard.md",
    "references/chinese-academic-human-voice.md",
    "templates/thesis_task_packet.md",
    "templates/thesis_contribution_spine.md",
    "templates/thesis_readiness_scorecard.md",
    "scripts/thesis_docx_smoke_check.py",
    "scripts/chinese_academic_voice_check.py",
]

JSON_FILES = [
    "manifest.json",
    "skill.config.json",
    "subjects.json",
    "evals/evals.json",
    "trigger_eval_queries.json",
]

SURFACE_CHECKS = {
    "SKILL.md": [
        "parameter/evidence provenance",
        "readiness scorecards",
        "final Word/PDF",
        "score_inflation",
        "final_export_drift",
        "pass probability",
        "completion percentage",
        "human_voice_drift",
        "chinese-academic-human-voice.md",
        "detector evasion",
    ],
    "system/coordinator.md": [
        "数值 / 参数来源状态",
        "score_inflation",
        "final_export_drift",
        "readiness_score_gap",
        "templates/thesis_readiness_scorecard.md",
        "human_voice_drift",
        "chinese-academic-human-voice.md",
    ],
    "system/routing.md": [
        "readiness scorecard",
        "parameter_provenance_gap",
        "docx_formula_object_gap",
        "figure_render_drift",
        "human_voice_drift",
        "作者声音",
    ],
    "system/guardrails.md": [
        "公式参数",
        "最终 Word/PDF",
        "90/100",
        "通过率",
        "完成百分比",
        "AI 检测器",
        "随机拆句",
    ],
    "roles/layout.md": [
        "scripts/thesis_docx_smoke_check.py",
        "Final delivered artifact smoke-check",
        "公式对象",
    ],
    "references/thesis-readiness-scorecard.md": [
        "not a pass probability",
        "Score bands and calibration",
        "High-score gates",
        "Blocking caps",
        "parameter-provenance gap",
    ],
    "references/thesis-readiness-audits.md": [
        "Final Delivered Artifact Smoke Check",
        "scripts/thesis_docx_smoke_check.py",
        "导出过程可能引入格式漂移",
    ],
    "templates/thesis_readiness_scorecard.md": [
        "This score is not a pass probability or completion percentage",
        "Final artifact smoke gates",
        "Blockers to the next band",
        "Blocking caps",
        "Methods, data, formulas and parameter provenance",
    ],
    "roles/draft.md": [
        "作者基于特定材料做出的判断",
        "chinese-academic-human-voice.md",
        "连接词只表达真实关系",
        "检测器分数",
    ],
    "roles/edit.md": [
        "恢复具体论证、作者判断和学科语体",
        "chinese-academic-human-voice.md",
        "去机械化修订流程",
        "AI 检测器分数",
    ],
    "roles/revise.md": [
        "chinese-academic-human-voice.md",
        "禁词表替换",
    ],
    "references/chinese-academic-human-voice.md": [
        "不是伪装成人工写作或迎合 AI 文本检测器",
        "论断—证据—推理—边界",
        "作者风格锚点",
        "反向提纲",
        "高频模式不是禁词表",
        "分离成稿与说明",
    ],
}


def fail(message: str) -> None:
    print(f"Validation failed: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_text(root: Path, rel: str) -> str:
    path = root / rel
    if not path.exists():
        fail(f"missing required file: {rel}")
    return path.read_text(encoding="utf-8")


def validate_frontmatter(root: Path) -> None:
    skill = read_text(root, "SKILL.md")
    if not skill.startswith("---\n"):
        fail("SKILL.md must start with YAML frontmatter")
    header_end = skill.find("\n---\n", 4)
    if header_end == -1:
        fail("SKILL.md frontmatter is not closed")
    header = skill[4:header_end]
    for key in ("name: thesis-writer", "description:"):
        if key not in header:
            fail(f"SKILL.md frontmatter missing {key}")
    keys = [line.split(":", 1)[0].strip() for line in header.splitlines() if ":" in line]
    if keys != ["name", "description"]:
        fail("SKILL.md frontmatter must contain only name and description in that order")
    desc_match = re.search(r"^description:\s*(.+)$", header, flags=re.MULTILINE)
    if not desc_match:
        fail("SKILL.md frontmatter missing description value")
    description = desc_match.group(1).strip()
    if len(description) >= 2 and description[0] == description[-1] and description[0] in {'"', "'"}:
        description = description[1:-1]
    description = description.replace('\\"', '"')
    if not description.startswith("Use when "):
        fail("SKILL.md description must start with `Use when `")
    if len(description) > 500:
        fail("SKILL.md description should stay at or below 500 characters")


def validate_json(root: Path) -> None:
    for rel in JSON_FILES:
        try:
            json.loads(read_text(root, rel))
        except json.JSONDecodeError as exc:
            fail(f"{rel} is invalid JSON: {exc}")


def validate_manifest(root: Path) -> None:
    manifest = json.loads(read_text(root, "manifest.json"))
    recommended = set(manifest.get("recommended_files", []))
    for rel in (
        "templates/thesis_contribution_spine.md",
        "templates/thesis_readiness_scorecard.md",
        "references/thesis-readiness-scorecard.md",
        "references/chinese-academic-human-voice.md",
        "scripts/thesis_docx_smoke_check.py",
        "scripts/chinese_academic_voice_check.py",
    ):
        if rel not in recommended:
            fail(f"manifest recommended_files missing {rel}")

    capabilities = manifest.get("capabilities", {})
    for capability in (
        "readiness_scorecard",
        "parameter_provenance",
        "strict_readiness_calibration",
        "final_artifact_smoke_check",
        "word_export_validation",
        "thesis_contribution_spine",
        "contribution_confidence_architecture",
        "thesis_flaw_triage",
        "chinese_academic_human_voice",
        "formulaic_prose_diagnostics",
    ):
        if capabilities.get(capability) is not True:
            fail(f"manifest capability {capability} must be true")


def validate_eval_ids(root: Path) -> None:
    data = json.loads(read_text(root, "evals/evals.json"))
    evals = data.get("evals", [])
    ids = [item.get("id") for item in evals]
    if len(ids) != len(set(ids)):
        fail("evals/evals.json contains duplicate ids")
    for required in (29, 30, 31, 32, 36, 37, 38, 39):
        if required not in ids:
            fail(f"evals/evals.json missing eval id {required}")

    for eval_id in (36, 37, 38, 39):
        item = next(item for item in evals if item.get("id") == eval_id)
        expectations = item.get("expectations", [])
        if len(expectations) < 4:
            fail(f"eval id {eval_id} needs at least four human-voice expectations")


def validate_surface_terms(root: Path) -> None:
    for rel, terms in SURFACE_CHECKS.items():
        text = read_text(root, rel)
        for term in terms:
            if term not in text:
                fail(f"{rel} missing expected term: {term}")


def validate_contribution_spine_surface(root: Path) -> None:
    required_terms = {
        "SKILL.md": [
            "strongest defensible thesis contribution",
            "support architecture around the thesis contribution",
            "thesis flaw triage",
            "direct observation, model/simulation output, questionnaire evidence",
            "temporal alignment",
        ],
        "system/coordinator.md": [
            "最强可辩护论文贡献",
            "thesis_contribution_spine.md",
            "contribution_collapsed",
            "temporal_alignment_gap",
        ],
        "system/routing.md": [
            "thesis contribution spine",
            "contribution_collapse",
            "temporal_alignment_gap",
        ],
        "system/guardrails.md": [
            "论文贡献凝练",
            "temporal alignment",
        ],
        "roles/draft.md": [
            "最强可辩护论文贡献",
            "局限性先做分诊",
            "直接观察、模型/仿真输出、问卷证据",
        ],
        "roles/analyze.md": [
            "核心论文产物",
            "缺陷做分级",
            "时间匹配检查",
        ],
        "roles/revise.md": [
            "最强可辩护论文贡献",
            "thesis flaw triage",
        ],
        "roles/defense.md": [
            "最强可辩护论文贡献",
            "局限性在答辩中要分层防守",
        ],
        "references/thesis-readiness-scorecard.md": [
            "strongest defensible thesis contribution",
            "confidence architecture",
            "Limitations were not triaged",
        ],
        "references/thesis-readiness-audits.md": [
            "Contribution Spine And Limitation Triage",
            "核心论文产物",
            "时间匹配",
        ],
        "templates/thesis_contribution_spine.md": [
            "Strongest defensible thesis contribution",
            "Confidence architecture",
            "Temporal alignment boundary",
            "Thesis flaw triage",
        ],
        "templates/thesis_readiness_scorecard.md": [
            "Thesis contribution spine",
            "Confidence architecture",
            "Temporal alignment issue",
        ],
    }

    for rel, terms in required_terms.items():
        text = read_text(root, rel)
        for term in terms:
            if term not in text:
                fail(f"{rel} missing thesis contribution spine term: {term}")


def validate_human_voice_script(root: Path) -> None:
    script = root / "scripts/chinese_academic_voice_check.py"
    result = subprocess.run(
        [sys.executable, str(script), "--self-test"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"chinese academic voice checker self-test failed: {detail}")


def main() -> None:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    for rel in REQUIRED_FILES:
        if not (root / rel).exists():
            fail(f"missing required file: {rel}")
    validate_frontmatter(root)
    validate_json(root)
    validate_manifest(root)
    validate_eval_ids(root)
    validate_surface_terms(root)
    validate_contribution_spine_surface(root)
    validate_human_voice_script(root)
    print("Skill is valid!")


if __name__ == "__main__":
    main()
