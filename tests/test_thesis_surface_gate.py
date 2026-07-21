#!/usr/bin/env python3
"""Regression tests for thesis-facing output-surface separation."""

from __future__ import annotations

import importlib.util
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


SURFACE = load_module("thesis_surface_gate", "scripts/thesis_surface_gate.py")
REQUIREMENT = load_module("thesis_requirement_gate", "scripts/thesis_requirement_gate.py")


class ThesisSurfaceGateTests(unittest.TestCase):
    INCIDENT = (
        "大纲要求登记颗粒表面能，但核心论文没有报告三类颗粒在硅油中的表面能、"
        "Hamaker 常数或接触角测量。为避免把材料手册值当作本批样品证据，"
        "本章不补录名义表面能。相关影响由材料—液相—表面状态的组合项保留。"
    )

    def test_t0_incident_is_blocked_by_multiple_high_confidence_rules(self) -> None:
        hits = SURFACE.find_surface_traces(self.INCIDENT)
        codes = {hit["code"] for hit in hits}
        self.assertTrue(all(hit["severity"] == "T0" for hit in hits))
        self.assertIn("OUTLINE_REQUIREMENT_NARRATION", codes)
        self.assertIn("SOURCE_GAP_NARRATION", codes)
        self.assertIn("EDITORIAL_OMISSION_NARRATION", codes)
        self.assertIn("EVIDENCE_SUBSTITUTION_RATIONALE", codes)

    def test_self_contained_scientific_limitation_is_not_overblocked(self) -> None:
        text = (
            "本研究未对三类颗粒的界面参数进行独立测量，因此现有结果仅支持讨论"
            "材料—液相—表面状态的复合效应，不能识别单一表面能参数的独立贡献。"
        )
        self.assertEqual(SURFACE.find_surface_traces(text), [])

    def test_requirement_gate_includes_surface_hits_in_internal_trace_gate(self) -> None:
        stats = REQUIREMENT.measure(self.INCIDENT, None)
        self.assertTrue(stats.internal_trace_hits)
        self.assertTrue(
            any("OUTLINE_REQUIREMENT_NARRATION" in hit for hit in stats.internal_trace_hits)
        )


if __name__ == "__main__":
    unittest.main()
