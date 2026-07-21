#!/usr/bin/env python3
"""Regression tests for document-level thesis citation/evidence/source/term handling."""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


PIPELINE = load_module("thesis_document_pipeline", "scripts/thesis_document_pipeline.py")
VOICE = load_module("chinese_academic_voice_check", "scripts/chinese_academic_voice_check.py")


class ThesisDocumentPipelineTests(unittest.TestCase):
    def fixture(self) -> dict:
        return json.loads(
            (ROOT / "examples/document-pipeline/representative_input.json").read_text(
                encoding="utf-8"
            )
        )

    @staticmethod
    def research_section(package: dict) -> dict:
        return next(section for section in package["sections"] if section.get("kind") == "research_status")

    @staticmethod
    def codes(report: dict, field: str = "hard_errors") -> set[str]:
        return {item["code"] for item in report[field]}

    def test_representative_fixture_passes_all_document_gates(self) -> None:
        markdown, report = PIPELINE.compile_package(self.fixture())
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["hard_errors"], [])
        self.assertEqual(report["warnings"], [])
        self.assertEqual(
            [item["canonical_key"] for item in report["citation_audit"]["first_appearance_order"]],
            ["ext-review-2020", "ext-method-2021", "ext-boundary-2022", "author2024"],
        )
        self.assertIn("[1-3]", markdown)
        self.assertNotIn("unused-2023", report["citation_audit"]["bibliography_keys"])
        self.assertIn(
            "计算流体动力学—离散元法（computational fluid dynamics–discrete element method，CFD–DEM）",
            markdown,
        )
        self.assertIn("论断与题录均为合成回归测试材料", markdown)
        self.assertIn("未做现实文献核验", markdown)
        self.assertIn("不得复制、引用或移入真实学位论文", markdown)
        research_status = markdown.split("## 前期研究基础", 1)[0]
        self.assertNotIn("作者前期工作建立了初步耦合求解流程", research_status)

    def test_paragraph_move_and_delete_recompile_first_appearance_and_bibliography(self) -> None:
        package = self.fixture()
        section = self.research_section(package)
        paragraphs = section["paragraphs"]
        section["paragraphs"] = [
            paragraphs[2],
            paragraphs[0],
            paragraphs[1],
            paragraphs[3],
            paragraphs[4],
        ]
        markdown, report = PIPELINE.compile_package(package)
        order = [item["canonical_key"] for item in report["citation_audit"]["first_appearance_order"]]
        self.assertEqual(order[:3], ["ext-method-2021", "ext-boundary-2022", "ext-review-2020"])
        self.assertIn("[1-3]", markdown)

        package = self.fixture()
        section = self.research_section(package)
        paragraphs = section["paragraphs"]
        section["paragraphs"] = [paragraphs[2], paragraphs[3], paragraphs[4]]
        markdown, report = PIPELINE.compile_package(package)
        order = [item["canonical_key"] for item in report["citation_audit"]["first_appearance_order"]]
        self.assertEqual(order, ["ext-method-2021", "ext-boundary-2022", "author2024"])
        self.assertNotIn("回归测试外部综述 A", markdown)
        self.assertEqual(report["status"], "pass")

    def test_reference_dedup_uses_identity_and_does_not_merge_ambiguous_records(self) -> None:
        package = self.fixture()
        package["references"].append(
            {
                "key": "possible-collision",
                "title": "回归测试外部综述A（非真实文献）",
                "authors": ["另一位作者"],
                "year": 2021,
                "entry": "另一位作者. 相似但独立的合成条目[J]. 2021.",
                "fixture_only": True,
            }
        )
        _, report = PIPELINE.compile_package(package)
        groups = report["reference_deduplication"]["duplicate_groups"]
        self.assertTrue(any("ext-review-variant" in group["merged_keys"] for group in groups))
        self.assertEqual(report["reference_deduplication"]["canonical_reference_count"], 6)
        self.assertIn("POSSIBLE_REFERENCE_COLLISION", self.codes(report, "warnings"))

    def test_numeric_groups_are_sorted_and_compressed_by_configured_run(self) -> None:
        self.assertEqual(PIPELINE.compress_numbers([8, 3, 5], 3), "3,5,8")
        self.assertEqual(PIPELINE.compress_numbers([13, 10, 12, 11], 3), "10-13")
        self.assertEqual(PIPELINE.compress_numbers([3, 4], 3), "3,4")

    def test_author_year_style_is_preserved(self) -> None:
        package = self.fixture()
        package["citation_style"] = "author_year"
        markdown, report = PIPELINE.compile_package(package)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["citation_style"], "author_year")
        self.assertIn("（外部作者甲，2020）", markdown)
        self.assertNotIn("[1] 外部作者甲", markdown)
        self.assertIn("- 外部作者甲.", markdown)

    def test_fixed_or_mixed_citation_styles_block_compilation(self) -> None:
        package = self.fixture()
        self.research_section(package)["paragraphs"][0]["text"] += "旧编号[8]。"
        _, report = PIPELINE.compile_package(package)
        self.assertIn("FIXED_NUMERIC_CITATION_IN_DRAFT", self.codes(report))

        package = self.fixture()
        package["citation_style"] = "auto"
        package["school_rules"].pop("citation_style", None)
        self.research_section(package)["paragraphs"][0]["text"] += "旧制[8]与（Smith，2020）混用。"
        _, report = PIPELINE.compile_package(package)
        self.assertIn("MIXED_CITATION_STYLE", self.codes(report))

    def test_basic_claim_density_warns_but_consensus_keeps_multiple_evidence(self) -> None:
        package = self.fixture()
        definition = package["claims"][0]
        definition["evidence"] = [
            {"source_id": "src-ext-a", "relation": "review", "supports": "概念范围"},
            {"source_id": "src-ext-b", "relation": "background", "supports": "应用背景"},
            {"source_id": "src-ext-c", "relation": "background", "supports": "另一应用背景"},
        ]
        paragraph = self.research_section(package)["paragraphs"][0]
        paragraph["source_ids"] = ["src-ext-a", "src-ext-b", "src-ext-c"]
        paragraph["text"] = paragraph["text"].replace(
            "{{cite:ext-review-2020}}",
            "{{cite:ext-review-2020,ext-method-2021,ext-boundary-2022}}",
        )
        _, report = PIPELINE.compile_package(package)
        self.assertIn("BASIC_CLAIM_DENSE_CITATIONS", self.codes(report, "warnings"))

        _, baseline_report = PIPELINE.compile_package(self.fixture())
        self.assertNotIn(
            "CITATION_DENSITY_EXCEEDS_CLAIM_NEED", self.codes(baseline_report, "warnings")
        )

    def test_key_claim_requires_direct_or_explicit_contrary_evidence(self) -> None:
        package = self.fixture()
        controversy = next(item for item in package["claims"] if item["id"] == "claim-controversy")
        for evidence in controversy["evidence"]:
            evidence["relation"] = "background"
        _, report = PIPELINE.compile_package(package)
        self.assertIn("KEY_CLAIM_LACKS_DIRECT_EVIDENCE", self.codes(report))

    def test_ambiguous_paragraph_end_bundle_is_a_reasoned_soft_warning(self) -> None:
        package = self.fixture()
        paragraph = self.research_section(package)["paragraphs"][1]
        paragraph["claim_ids"].append("claim-definition")
        paragraph["citation_placement"] = "paragraph_end"
        _, report = PIPELINE.compile_package(package)
        self.assertIn("AMBIGUOUS_PARAGRAPH_END_CITATIONS", self.codes(report, "warnings"))

    def test_research_status_rejects_per_paragraph_thesis_link_and_early_synthesis(self) -> None:
        package = self.fixture()
        research = self.research_section(package)
        research["paragraphs"][0]["text"] += "这为本文提供了研究基础。"
        research["paragraphs"][1]["function"] = "synthesis_existing"
        research["paragraphs"][1]["synthesis_components"] = ["existing"]
        _, report = PIPELINE.compile_package(package)
        codes = self.codes(report)
        self.assertIn("PREMATURE_THESIS_LINK", codes)
        self.assertIn("RESEARCH_SYNTHESIS_TOO_EARLY", codes)

    def test_author_paper_is_rejected_from_research_status_even_when_published(self) -> None:
        package = self.fixture()
        paragraph = self.research_section(package)["paragraphs"][0]
        paragraph["source_ids"].append("src-author-paper")
        paragraph["text"] += "作者成果{{cite:author2024}}。"
        _, report = PIPELINE.compile_package(package)
        codes = self.codes(report)
        self.assertIn("AUTHOR_WORK_IN_RESEARCH_STATUS", codes)
        self.assertIn("NONEXTERNAL_CITATION_IN_RESEARCH_STATUS", codes)
        self.assertIn("AUTHOR_MATCH_CITATION_IN_RESEARCH_STATUS", codes)

    def test_author_work_mislabelled_external_still_blocks(self) -> None:
        package = self.fixture()
        author_source = next(item for item in package["sources"] if item["id"] == "src-author-paper")
        author_source["source_class"] = "external_academic"
        paragraph = self.research_section(package)["paragraphs"][0]
        paragraph["source_ids"].append("src-author-paper")
        paragraph["text"] += "相关研究{{cite:author2024}}。"
        _, report = PIPELINE.compile_package(package)
        self.assertIn("AUTHORSHIP_CLASS_CONFLICT", self.codes(report))
        self.assertIn("AUTHOR_MATCH_IN_RESEARCH_STATUS", self.codes(report))

    def test_corresponding_author_email_participates_in_author_identity_matching(self) -> None:
        package = self.fixture()
        package["author_identity"]["emails"] = ["author@example.test"]
        reference = next(item for item in package["references"] if item["key"] == "ext-review-2020")
        reference["corresponding_author_emails"] = ["AUTHOR@example.test"]
        _, report = PIPELINE.compile_package(package)
        self.assertIn("AUTHORSHIP_CLASS_CONFLICT", self.codes(report))
        reasons = report["source_isolation"]["author_matches"]["ext-review-2020"]
        self.assertIn("corresponding author email matched", reasons)

    def test_unknown_source_requires_author_confirmation(self) -> None:
        package = self.fixture()
        package["sources"].append({"id": "uncertain", "source_class": "unknown"})
        self.research_section(package)["paragraphs"][0]["source_ids"].append("uncertain")
        _, report = PIPELINE.compile_package(package)
        self.assertIn("RESEARCH_STATUS_UNKNOWN_SOURCE", self.codes(report))
        confirmation_codes = {item["code"] for item in report["author_confirmation_required"]}
        self.assertIn("RESEARCH_STATUS_UNKNOWN_SOURCE", confirmation_codes)

    def test_lightly_rewritten_author_material_is_caught_by_registered_fingerprint(self) -> None:
        package = self.fixture()
        author_source = next(item for item in package["sources"] if item["id"] == "src-author-paper")
        author_source["content_snippets"] = [
            "该流程通过分阶段耦合求解显著降低训练误差并保持跨工况稳定"
        ]
        author_source["distinctive_facts"] = ["训练误差降低37%"]
        paragraph = self.research_section(package)["paragraphs"][0]
        paragraph["text"] = (
            "已有研究称，该流程通过分阶段耦合求解显著降低训练误差并保持跨工况稳定"
            "{{cite:ext-review-2020}}。训练误差降低37%。"
        )
        _, report = PIPELINE.compile_package(package)
        codes = self.codes(report)
        self.assertIn("NONEXTERNAL_TEXT_REUSE_IN_RESEARCH_STATUS", codes)
        self.assertIn("NONEXTERNAL_RESULT_FINGERPRINT_IN_RESEARCH_STATUS", codes)

    def test_nonexternal_claim_evidence_cannot_construct_research_gap(self) -> None:
        package = self.fixture()
        gap = next(item for item in package["claims"] if item["id"] == "claim-gap")
        gap["evidence"] = [
            {
                "source_id": "src-current-thesis",
                "relation": "direct",
                "supports": "当前论文方案反向声明空白",
            }
        ]
        _, report = PIPELINE.compile_package(package)
        self.assertIn("NONEXTERNAL_EVIDENCE_IN_RESEARCH_STATUS", self.codes(report))

    def test_process_feedback_in_manuscript_is_a_hard_surface_error(self) -> None:
        package = self.fixture()
        section = next(item for item in package["sections"] if item.get("kind") == "current_work")
        section["paragraphs"].append(
            {
                "id": "surface-leak",
                "text": (
                    "大纲要求登记颗粒表面能，但核心论文没有报告接触角测量。"
                    "本章不补录名义表面能。"
                ),
                "source_ids": [],
                "claim_ids": [],
            }
        )
        _, report = PIPELINE.compile_package(package)
        self.assertIn("THESIS_SURFACE_LEAK", self.codes(report))
        self.assertEqual(report["output_surface"]["status"], "blocked")
        self.assertEqual(report["output_surface"]["severity"], "T0")

    def test_scientific_limitation_remains_allowed_on_manuscript_surface(self) -> None:
        package = self.fixture()
        section = next(item for item in package["sections"] if item.get("kind") == "current_work")
        section["paragraphs"].append(
            {
                "id": "scientific-boundary",
                "text": (
                    "本研究未对界面参数进行独立测量，因此现有结果不能识别"
                    "单一表面能参数的独立贡献。"
                ),
                "source_ids": [],
                "claim_ids": [],
            }
        )
        _, report = PIPELINE.compile_package(package)
        self.assertNotIn("THESIS_SURFACE_LEAK", self.codes(report))
        self.assertEqual(report["output_surface"]["status"], "pass")

    def test_nonmanuscript_paragraph_cannot_remain_in_document_package(self) -> None:
        package = self.fixture()
        section = next(item for item in package["sections"] if item.get("kind") == "current_work")
        section["paragraphs"].append(
            {
                "id": "feedback-in-package",
                "delivery_surface": "user_feedback",
                "text": "请作者补充界面参数测量。",
                "source_ids": [],
                "claim_ids": [],
            }
        )
        _, report = PIPELINE.compile_package(package)
        self.assertIn("NONMANUSCRIPT_SURFACE_IN_DOCUMENT_PACKAGE", self.codes(report))
        self.assertEqual(report["output_surface"]["status"], "blocked")

    def test_repeated_term_definitions_are_collapsed_to_true_first_use(self) -> None:
        package = self.fixture()
        research = self.research_section(package)
        first = research["paragraphs"][0]
        second = research["paragraphs"][1]
        full = "计算流体动力学（computational fluid dynamics，CFD）"
        first["text"] = first["text"].replace("CFD", full, 1)
        second["text"] += f"后续再次写成{full}。"
        markdown, report = PIPELINE.compile_package(package)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(markdown.count(full), 1)

    def test_partitioned_abstracts_and_body_define_terms_independently(self) -> None:
        package = self.fixture()
        package["term_policy"]["partitions"].update(
            {
                "zh_abstract": {"define": True, "format": "zh_en_abbr"},
                "en_abstract": {"define": True, "format": "en_abbr"},
            }
        )
        package["sections"] = [
            {
                "id": "abstract-zh",
                "title": "摘要",
                "kind": "abstract",
                "partition": "zh_abstract",
                "paragraphs": [{"id": "zh-a", "text": "CFD用于数值求解。"}],
            },
            {
                "id": "abstract-en",
                "title": "Abstract",
                "kind": "abstract",
                "partition": "en_abstract",
                "paragraphs": [{"id": "en-a", "text": "CFD is used for numerical solution."}],
            },
        ] + package["sections"]
        markdown, report = PIPELINE.compile_package(package)
        definitions = [item for item in report["terminology"]["definitions"] if item["abbr"] == "CFD"]
        self.assertEqual({item["partition"] for item in definitions}, {"zh_abstract", "en_abstract", "body"})
        self.assertIn("computational fluid dynamics (CFD) is used", markdown)

    def test_special_position_policy_defers_title_use_or_expands_caption(self) -> None:
        package = self.fixture()
        research = self.research_section(package)
        research["title"] = "CFD研究现状"
        markdown, report = PIPELINE.compile_package(package)
        cfd_definition = next(
            item for item in report["terminology"]["definitions"] if item["abbr"] == "CFD"
        )
        self.assertEqual(cfd_definition["location"], "2.2/rs-p1")
        self.assertIn("## CFD研究现状", markdown)

        package = self.fixture()
        package["term_policy"]["special_positions"]["figure_caption"] = "define_here"
        research = self.research_section(package)
        research["paragraphs"].insert(
            0,
            {
                "id": "caption-1",
                "surface_kind": "figure_caption",
                "function": "representative_studies",
                "text": "CFD结果示意。",
                "source_ids": [],
                "claim_ids": [],
            },
        )
        markdown, report = PIPELINE.compile_package(package)
        cfd_definition = next(
            item for item in report["terminology"]["definitions"] if item["abbr"] == "CFD"
        )
        self.assertEqual(cfd_definition["location"], "2.2/caption-1")
        self.assertIn("计算流体动力学（computational fluid dynamics，CFD）结果示意", markdown)

    def test_special_position_without_following_body_definition_requires_confirmation(self) -> None:
        package = self.fixture()
        research = self.research_section(package)
        research["title"] = "CFD研究现状"
        research["paragraphs"][0]["text"] = research["paragraphs"][0]["text"].replace(
            "CFD", "数值流体方法"
        )
        _, report = PIPELINE.compile_package(package)
        self.assertIn("SPECIAL_TERM_WITHOUT_BODY_DEFINITION", self.codes(report))
        confirmation_codes = {item["code"] for item in report["author_confirmation_required"]}
        self.assertIn("SPECIAL_TERM_WITHOUT_BODY_DEFINITION", confirmation_codes)

    def test_term_registry_conflicts_and_unregistered_acronyms_block(self) -> None:
        package = self.fixture()
        package["terms"].append(
            {"zh": "另一中文名称", "en": "different full name", "abbr": "CFD", "aliases": []}
        )
        self.research_section(package)["paragraphs"][0]["text"] += "另有XYZ方法。"
        _, report = PIPELINE.compile_package(package)
        codes = self.codes(report)
        self.assertIn("ABBREVIATION_TERM_CONFLICT", codes)
        self.assertIn("ABBREVIATION_CHINESE_NAME_CONFLICT", codes)
        self.assertIn("UNREGISTERED_ABBREVIATION", codes)

        package = self.fixture()
        package["terms"].append(
            {
                "zh": "计算流体动力学别名",
                "en": "computational fluid dynamics",
                "abbr": "DCF",
                "aliases": [],
            }
        )
        _, report = PIPELINE.compile_package(package)
        self.assertIn("ENGLISH_TERM_ABBREVIATION_CONFLICT", self.codes(report))

    def test_nonstandard_exemption_without_basis_warns(self) -> None:
        package = self.fixture()
        package["term_policy"]["exemptions"].append("XYZ")
        _, report = PIPELINE.compile_package(package)
        self.assertIn("ABBREVIATION_EXEMPTION_UNJUSTIFIED", self.codes(report, "warnings"))


class ChineseAcademicVoiceRegressionTests(unittest.TestCase):
    def test_formulaic_review_structure_is_reported_with_specific_reasons(self) -> None:
        text = (
            "已有研究介绍第一类方法，为本文提供了参考。\n\n"
            "已有研究介绍第二类方法，因此为本文奠定了基础。\n\n"
            "已有研究介绍第三类方法，由此可见仍需进一步研究。"
        )
        report = VOICE.analyze(text)
        rules = set(report["rule_counts"])
        self.assertIn("repeated_opening_pattern_run", rules)
        self.assertIn("repeated_summary_closure_run", rules)
        self.assertIn("repeated_thesis_linking", rules)
        self.assertNotIn("AI", " ".join(item["label"] for item in report["findings"]))

    def test_argument_driven_review_does_not_trigger_new_structure_rules(self) -> None:
        text = (
            "早期工作主要比较边界离散方式，误差差异集中在强梯度区域[1]。\n\n"
            "与此不同，后续研究把问题转向稀疏观测；一种路线获得稳定结果[2]，另一种路线在刚性方程上失稳[3]。\n\n"
            "现有证据已经覆盖单一条件，却尚未同时检验多相耦合、稀疏观测和跨工况迁移[3]。"
        )
        report = VOICE.analyze(text)
        rules = set(report["rule_counts"])
        self.assertNotIn("repeated_opening_pattern_run", rules)
        self.assertNotIn("repeated_summary_closure_run", rules)
        self.assertNotIn("repeated_thesis_linking", rules)


if __name__ == "__main__":
    unittest.main()
