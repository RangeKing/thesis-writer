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
    "VERSION",
    "CHANGELOG.md",
    "manifest.json",
    "skill.config.json",
    "evals/evals.json",
    "trigger_eval_queries.json",
    "system/coordinator.md",
    "system/routing.md",
    "system/guardrails.md",
    "references/thesis-readiness-audits.md",
    "references/thesis-readiness-scorecard.md",
    "references/thesis-reviewer-response.md",
    "references/thesis-proposal-guide.md",
    "references/thesis-midterm-guide.md",
    "references/thesis-codesign-discussion.md",
    "references/thesis-writing-craft.md",
    "system/model-adaptation.md",
    "profiles/guided.md",
    "templates/thesis_decisions.md",
    "templates/thesis_proposal_brief.md",
    "templates/thesis_midterm_report.md",
    "roles/proposal.md",
    "roles/midterm.md",
    "docs/proposal-midterm-research.md",
    "docs/design-evidence.md",
    "references/chinese-academic-human-voice.md",
    "references/thesis-figure-planning.md",
    "references/document-level-thesis-pipeline.md",
    "references/citation-and-evidence-management.md",
    "references/research-status-and-source-isolation.md",
    "references/terminology-and-abbreviation-management.md",
    "references/document-pipeline-before-after.md",
    "references/thesis-output-surface-separation.md",
    "templates/thesis_task_packet.md",
    "templates/thesis_contribution_spine.md",
    "templates/thesis_readiness_scorecard.md",
    "templates/thesis_figure_plan.md",
    "templates/thesis_document_package.json",
    "templates/source_registry.md",
    "templates/claim_evidence_map.md",
    "templates/research_status_plan.md",
    "templates/terminology_registry.md",
    "templates/document_pipeline_report.md",
    "templates/thesis_output_surface_register.md",
    "scripts/thesis_docx_smoke_check.py",
    "scripts/thesis_consistency_check.py",
    "scripts/thesis_milestone_check.py",
    "scripts/chinese_academic_voice_check.py",
    "scripts/thesis_requirement_gate.py",
    "scripts/thesis_surface_gate.py",
    "scripts/thesis_document_pipeline.py",
    "tests/test_thesis_document_pipeline.py",
    "tests/test_thesis_surface_gate.py",
    "tests/test_thesis_consistency_check.py",
    "tests/test_thesis_milestone_check.py",
    "examples/document-pipeline/representative_input.json",
    "examples/document-pipeline/before.md",
    "examples/document-pipeline/after.md",
    "examples/document-pipeline/audit.json",
    "examples/document-pipeline/README.md",
]

JSON_FILES = [
    "manifest.json",
    "skill.config.json",
    "subjects.json",
    "evals/evals.json",
    "trigger_eval_queries.json",
    "templates/thesis_document_package.json",
    "examples/document-pipeline/representative_input.json",
    "examples/document-pipeline/audit.json",
]

DOCUMENT_PIPELINE_SURFACE_CHECKS = {
    "SKILL.md": [
        "document-level pipeline",
        "stable citation keys",
        "templates/claim_evidence_map.md",
        "author paper remains author work",
        "document-level terminology registry",
        "scripts/thesis_document_pipeline.py",
    ],
    "system/coordinator.md": [
        "document_pipeline_gap",
        "citation_key_drift",
        "author_work_leak",
        "term_registry_gap",
    ],
    "system/routing.md": [
        "稳定引用键",
        "研究现状只读 external_academic",
        "templates/terminology_registry.md",
    ],
    "system/guardrails.md": [
        "顺序编码制",
        "外部学术文献",
        "论断—证据映射",
        "全文共享术语表",
    ],
    "roles/scout.md": [
        "templates/source_registry.md",
        "templates/claim_evidence_map.md",
        "external_academic",
    ],
    "roles/cite.md": [
        "稳定引用键",
        "最终首次出现顺序",
        "scripts/thesis_document_pipeline.py",
    ],
    "roles/draft.md": [
        "作者小论文",
        "研究现状",
        "共享术语注册表",
    ],
    "roles/edit.md": [
        "三段以上",
        "按注册表重算首次定义",
        "scripts/chinese_academic_voice_check.py",
    ],
    "references/document-level-thesis-pipeline.md": [
        "### 1. 规范识别",
        "### 11. 最终输出",
        "全文编译器",
    ],
    "references/citation-and-evidence-management.md": [
        "{{cite:",
        "首次出现",
        "基础概念引用密度异常",
    ],
    "references/research-status-and-source-isolation.md": [
        "外部学术文献",
        "作者已发表/投稿/在写小论文",
        "已有成果",
        "尚存问题",
        "本文切入点",
    ],
    "references/terminology-and-abbreviation-management.md": [
        "中文全称（英文全称，英文缩写）",
        "zh_abstract",
        "en_abstract",
        "body",
    ],
    "references/thesis-output-surface-separation.md": [
        "manuscript",
        "user_feedback",
        "internal_register",
        "THESIS_SURFACE_LEAK",
    ],
}

SURFACE_CHECKS = {
    "SKILL.md": [
        "numerical provenance",
        "readiness scorecards",
        "final Word/PDF",
        "score_inflation",
        "final_export_drift",
        "pass probability",
        "completion percentage",
        "human_voice_drift",
        "chinese-academic-human-voice.md",
        "detector evasion",
        "requirement contract",
        "two provenance surfaces",
        "thesis_figure_plan.md",
        "thesis_requirement_gate.py",
        "thesis_surface_gate.py",
    ],
    "system/coordinator.md": [
        "数值 / 参数来源状态",
        "score_inflation",
        "final_export_drift",
        "readiness_score_gap",
        "templates/thesis_readiness_scorecard.md",
        "human_voice_drift",
        "chinese-academic-human-voice.md",
        "定量验收合同",
        "source_label_leak",
        "figure_generation_gap",
        "output_surface_leak",
    ],
    "system/routing.md": [
        "readiness scorecard",
        "parameter_provenance_gap",
        "docx_formula_object_gap",
        "figure_render_drift",
        "human_voice_drift",
        "作者声音",
        "requirement_gate_gap",
        "literature_count_gap",
        "thesis-figure-planning.md",
        "thesis-output-surface-separation.md",
    ],
    "system/guardrails.md": [
        "公式参数",
        "最终 Word/PDF",
        "90/100",
        "通过率",
        "完成百分比",
        "AI 检测器",
        "随机拆句",
        "支撑论文",
        "主动检索",
        "图件",
        "T0",
    ],
    "roles/layout.md": [
        "scripts/thesis_docx_smoke_check.py",
        "Final delivered artifact smoke-check",
        "公式对象",
        "thesis_requirement_gate.py",
        "thesis_figure_plan.md",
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
        "requirement contract",
        "支撑论文",
        "figure plan",
    ],
    "roles/scout.md": [
        "主动搜索",
        "题录核验",
        "frozen target",
        "integrated-and-cited",
    ],
    "roles/cite.md": [
        "requirement contract",
        "integrated-and-cited",
        "支撑论文",
    ],
    "roles/analyze.md": [
        "Python/R/MATLAB/GIS",
        "图片生成工具",
        "可复现",
    ],
    "templates/thesis_figure_plan.md": [
        "Argumentative job",
        "Generation route",
        "figure-plan gate",
    ],
    "templates/thesis_task_packet.md": [
        "Quantitative Requirement Contract",
        "Thesis-facing Provenance",
        "Figure Plan",
        "Output Surface Separation",
    ],
    "templates/thesis_output_surface_register.md": [
        "manuscript",
        "user_feedback",
        "internal_register",
        "process-language scan",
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
    "references/thesis-figure-planning.md": [
        "Start With A Figure Plan",
        "Choose The Generation Route From The Claim",
        "Python or the domain analysis stack",
        "image-generation plugin/tool",
        "Completion Gate",
    ],
    "references/thesis-output-surface-separation.md": [
        "三个输出面",
        "缺口处置记录",
        "科学解释边界",
        "T0",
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
        "references/thesis-reviewer-response.md",
        "references/thesis-proposal-guide.md",
        "references/thesis-midterm-guide.md",
        "references/thesis-codesign-discussion.md",
        "references/thesis-writing-craft.md",
        "system/model-adaptation.md",
        "profiles/guided.md",
        "templates/thesis_decisions.md",
        "templates/thesis_proposal_brief.md",
        "templates/thesis_midterm_report.md",
        "roles/proposal.md",
        "roles/midterm.md",
        "references/chinese-academic-human-voice.md",
        "references/thesis-figure-planning.md",
        "templates/thesis_figure_plan.md",
        "scripts/thesis_docx_smoke_check.py",
        "scripts/thesis_consistency_check.py",
        "scripts/thesis_milestone_check.py",
        "scripts/thesis_requirement_gate.py",
        "scripts/chinese_academic_voice_check.py",
        "scripts/thesis_document_pipeline.py",
        "templates/thesis_document_package.json",
        "templates/source_registry.md",
        "templates/claim_evidence_map.md",
        "templates/research_status_plan.md",
        "templates/terminology_registry.md",
        "templates/document_pipeline_report.md",
        "references/document-level-thesis-pipeline.md",
        "references/citation-and-evidence-management.md",
        "references/research-status-and-source-isolation.md",
        "references/terminology-and-abbreviation-management.md",
        "references/document-pipeline-before-after.md",
        "references/thesis-output-surface-separation.md",
        "templates/thesis_output_surface_register.md",
        "scripts/thesis_surface_gate.py",
    ):
        if rel not in recommended:
            fail(f"manifest recommended_files missing {rel}")

    capabilities = manifest.get("capabilities", {})
    for capability in (
        "readiness_scorecard",
        "codesign_discussion_gate",
        "model_portability_adaptation",
        "main_text_discipline_and_modality_craft",
        "multi_panel_figure_qa",
        "forensic_consistency_audit",
        "statistical_failure_mode_audit",
        "reviewer_action_status_separation",
        "proposal_report_workflow",
        "midterm_report_workflow",
        "parameter_provenance",
        "strict_readiness_calibration",
        "final_artifact_smoke_check",
        "word_export_validation",
        "thesis_contribution_spine",
        "contribution_confidence_architecture",
        "thesis_flaw_triage",
        "chinese_academic_human_voice",
        "formulaic_prose_diagnostics",
        "quantitative_requirement_contract",
        "automatic_literature_gap_search",
        "thesis_facing_source_isolation",
        "thesis_output_surface_separation",
        "thesis_surface_gate",
        "figure_planning_and_generation",
        "reproducible_data_figures",
        "document_level_thesis_pipeline",
        "stable_citation_keys",
        "first_appearance_citation_compilation",
        "reference_deduplication",
        "claim_evidence_mapping",
        "author_work_research_status_isolation",
        "research_status_structure_planning",
        "terminology_abbreviation_registry",
        "partitioned_abbreviation_definition",
    ):
        if capabilities.get(capability) is not True:
            fail(f"manifest capability {capability} must be true")


def validate_eval_ids(root: Path) -> None:
    data = json.loads(read_text(root, "evals/evals.json"))
    evals = data.get("evals", [])
    ids = [item.get("id") for item in evals]
    if len(ids) != len(set(ids)):
        fail("evals/evals.json contains duplicate ids")
    for required in (
        29, 30, 31, 32, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52,
        53, 54, 55, 56, 57, 58, 59,
    ):
        if required not in ids:
            fail(f"evals/evals.json missing eval id {required}")

    for eval_id in (36, 37, 38, 39):
        item = next(item for item in evals if item.get("id") == eval_id)
        expectations = item.get("expectations", [])
        if len(expectations) < 4:
            fail(f"eval id {eval_id} needs at least four human-voice expectations")

    for eval_id in (40, 41, 42):
        item = next(item for item in evals if item.get("id") == eval_id)
        expectations = item.get("expectations", [])
        if len(expectations) < 5:
            fail(f"eval id {eval_id} needs at least five requirement/figure expectations")

    for eval_id in (43, 44, 45, 46, 47, 48, 49):
        item = next(item for item in evals if item.get("id") == eval_id)
        expectations = item.get("expectations", [])
        if len(expectations) < 7:
            fail(f"eval id {eval_id} needs at least seven document-pipeline expectations")

    for eval_id in (50, 51, 52):
        item = next(item for item in evals if item.get("id") == eval_id)
        expectations = item.get("expectations", [])
        if len(expectations) < 7:
            fail(f"eval id {eval_id} needs at least seven output-surface expectations")

    for eval_id in (53, 54, 55, 56, 57, 58, 59):
        item = next(item for item in evals if item.get("id") == eval_id)
        expectations = item.get("expectations", [])
        if len(expectations) < 5:
            fail(f"eval id {eval_id} needs at least five v1.0 expectations")


def validate_version_sync(root: Path) -> None:
    version = read_text(root, "VERSION").strip()
    manifest = json.loads(read_text(root, "manifest.json"))
    if manifest.get("version") != version:
        fail(f"VERSION ({version}) does not match manifest.json version ({manifest.get('version')})")


def validate_surface_terms(root: Path) -> None:
    for rel, terms in SURFACE_CHECKS.items():
        text = read_text(root, rel)
        for term in terms:
            if term not in text:
                fail(f"{rel} missing expected term: {term}")

    for rel, terms in DOCUMENT_PIPELINE_SURFACE_CHECKS.items():
        text = read_text(root, rel)
        for term in terms:
            if term not in text:
                fail(f"{rel} missing document-pipeline term: {term}")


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


def validate_requirement_gate_script(root: Path) -> None:
    script = root / "scripts/thesis_requirement_gate.py"
    result = subprocess.run(
        [sys.executable, str(script), "--self-test"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"thesis requirement gate self-test failed: {detail}")


def validate_consistency_check_script(root: Path) -> None:
    script = root / "scripts/thesis_consistency_check.py"
    result = subprocess.run(
        [sys.executable, str(script), "--self-test"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"thesis consistency checker self-test failed: {detail}")


def validate_milestone_check_script(root: Path) -> None:
    script = root / "scripts/thesis_milestone_check.py"
    result = subprocess.run(
        [sys.executable, str(script), "--self-test"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"thesis milestone checker self-test failed: {detail}")


def validate_surface_gate_script(root: Path) -> None:
    script = root / "scripts/thesis_surface_gate.py"
    result = subprocess.run(
        [sys.executable, str(script), "--self-test"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"thesis surface gate self-test failed: {detail}")


def validate_document_pipeline_script(root: Path) -> None:
    script = root / "scripts/thesis_document_pipeline.py"
    result = subprocess.run(
        [sys.executable, str(script), "--self-test"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"thesis document pipeline self-test failed: {detail}")

    representative = root / "examples/document-pipeline/representative_input.json"
    result = subprocess.run(
        [sys.executable, str(script), str(representative), "--json", "--strict"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"representative document pipeline fixture failed: {detail}")
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        fail(f"representative document pipeline report is invalid JSON: {exc}")
    if report.get("status") != "pass" or report.get("hard_errors"):
        fail("representative document pipeline fixture did not clear hard gates")


def validate_regression_suite(root: Path) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-q"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"document pipeline regression suite failed: {detail}")


def main() -> None:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    for rel in REQUIRED_FILES:
        if not (root / rel).exists():
            fail(f"missing required file: {rel}")
    validate_frontmatter(root)
    validate_json(root)
    validate_version_sync(root)
    validate_manifest(root)
    validate_eval_ids(root)
    validate_surface_terms(root)
    validate_contribution_spine_surface(root)
    validate_human_voice_script(root)
    validate_consistency_check_script(root)
    validate_milestone_check_script(root)
    validate_surface_gate_script(root)
    validate_requirement_gate_script(root)
    validate_document_pipeline_script(root)
    validate_regression_suite(root)
    print("Skill is valid!")


if __name__ == "__main__":
    main()
