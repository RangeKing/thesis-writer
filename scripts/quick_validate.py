#!/usr/bin/env python3
"""Lightweight validation for the thesis-writer skill package."""

from __future__ import annotations

import json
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
    "templates/thesis_task_packet.md",
    "templates/thesis_readiness_scorecard.md",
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
        "thesis-readiness scorecard",
        "pass probability",
        "completion percentage",
    ],
    "system/coordinator.md": [
        "数值 / 参数来源状态",
        "readiness_score_gap",
        "templates/thesis_readiness_scorecard.md",
    ],
    "system/routing.md": [
        "readiness scorecard",
        "parameter_provenance_gap",
    ],
    "system/guardrails.md": [
        "公式参数",
        "通过率",
        "完成百分比",
    ],
    "references/thesis-readiness-scorecard.md": [
        "not a pass probability",
        "Blocking caps",
        "parameter-provenance gap",
    ],
    "templates/thesis_readiness_scorecard.md": [
        "This score is not a pass probability or completion percentage",
        "Blocking caps",
        "Methods, data, formulas and parameter provenance",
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
        "templates/thesis_readiness_scorecard.md",
        "references/thesis-readiness-scorecard.md",
    ):
        if rel not in recommended:
            fail(f"manifest recommended_files missing {rel}")

    capabilities = manifest.get("capabilities", {})
    for capability in ("readiness_scorecard", "parameter_provenance"):
        if capabilities.get(capability) is not True:
            fail(f"manifest capability {capability} must be true")


def validate_eval_ids(root: Path) -> None:
    data = json.loads(read_text(root, "evals/evals.json"))
    evals = data.get("evals", [])
    ids = [item.get("id") for item in evals]
    if len(ids) != len(set(ids)):
        fail("evals/evals.json contains duplicate ids")
    for required in (29, 30):
        if required not in ids:
            fail(f"evals/evals.json missing eval id {required}")


def validate_surface_terms(root: Path) -> None:
    for rel, terms in SURFACE_CHECKS.items():
        text = read_text(root, rel)
        for term in terms:
            if term not in text:
                fail(f"{rel} missing expected term: {term}")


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
    print("Skill is valid!")


if __name__ == "__main__":
    main()
