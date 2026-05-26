# Thesis Readiness Scorecard

Use this reference when the user asks for a thesis score, completion gap, distance to submission, blind-review readiness, defense readiness, or a target-requirement progress check.

## Purpose and limits

The scorecard turns a thesis-readiness assessment into a structured gap artifact. It helps the user decide what to fix next and which route should handle the fix.

The score is not a pass probability, school decision prediction, defense result prediction, or exact completion percentage. It is a heuristic diagnosis of visible gaps under the materials currently available.

Do not use the score to hide uncertainty. If the thesis text, school template, figures, tables, appendices, references, supervisor comments, or defense materials are incomplete, mark confidence as low or provisional and apply the relevant cap.

## Mandatory triggers

Run this scorecard when any of the following is true:

- the user asks for a score, rating, readiness index, completion gap, or "还差多少"
- the user asks whether the thesis can be submitted, sent to blind review, finalized, defended, or used for graduation
- the user asks what to fix first to reach submission, blind-review, final-manuscript, or defense requirements
- a task packet or external goal includes a target score, stop condition, or readiness objective

## Evidence basis and confidence

Classify what was actually inspected:

- `complete_thesis`: main text, references, figures/tables, formulas, appendices, and target requirements were available.
- `thesis_only`: thesis text was available, but some package, template, appendix, export, or defense materials were missing.
- `partial_artifact`: only selected sections, a table/figure set, a checkpoint, or comments were available.
- `verbal_summary`: no inspectable thesis artifact was available.

Set confidence:

- `high`: complete thesis or enough source artifacts and target requirements were inspected.
- `medium`: thesis text is available, but package, template, appendix, export, or defense checks are incomplete.
- `low`: only partial artifacts, old checkpoints, screenshots, or verbal summaries were available.

## Scoring dimensions

Use a 100-point score. Award points only for inspectable evidence.

| Dimension | Points | What to check |
|---|---:|---|
| Topic fit, research question and thesis-level contribution | 12 | Degree-level scope, clear question, non-inflated contribution |
| Literature positioning and citation adequacy | 12 | Core literature, citation support, GB/T consistency, missing fields |
| Methods, data, formulas and parameter provenance | 16 | Data basis, method transparency, formula variables, sourced parameters, sensitivity or uncertainty needs |
| Results, discussion depth and claim calibration | 14 | Results support conclusions, discussion explains mechanisms and boundaries |
| Structure, chapter logic and academic writing quality | 10 | Chapter roles, transitions, coherent argument, non-AI thesis expression |
| Figures, tables, equations, appendices and cross-references | 12 | Numbering, units, captions, appendix existence, main-text pointers |
| School template, layout and Word/PDF export consistency | 10 | Template priority, headings, pages, 目录, export drift |
| Revision response and source coverage | 8 | Supervisor/blind-review comments mapped to actions and status |
| Defense claims, timing and Q&A support | 6 | Innovation/contribution, speaking plan, likely questions, evidence-backed answers |

## Blocking caps

Apply caps after summing the dimensions. Explain every cap.

- No concrete thesis artifact: cap at 45.
- No target state or school/college requirement: cap confidence at low and cap at 70.
- Unsupported core result, fabricated support, or unresolved parameter-provenance gap in a central claim: cap at 40 until fixed.
- Main claim stronger than available evidence: cap at 60.
- Serious methods opacity, unclear data basis, missing formula definitions, or non-reproducible analysis basis: cap at 65.
- Figure, table, equation, appendix, or citation drift affecting key claims: cap at 70.
- Missing or clearly inadequate citation coverage for core thesis claims: cap at 75.
- School-template, Word/PDF export, or final-layout blocker: cap at 80.
- Internal trace leakage, local filenames, scripts, commands, or checkpoint residue in thesis-facing text: cap at 80.
- Missing defense package support for claimed innovations or likely Q&A: cap at 85 for defense readiness.

Caps do not imply the thesis is weak overall; they identify why it is not yet credible for the stated target state.

## Repair loop

When the scorecard shows a gap:

1. Identify the top three score-limiting dimensions.
2. Convert each into a route-specific next action: `revise`, `cite`, `layout`, `analyze`, `draft`, `edit`, or `defense`.
3. Record required source coverage and author input.
4. Set a stop condition for rescore.
5. Rescore only changed dimensions unless the chapter structure, evidence base, or target state changed globally.

Do not optimize the score by adding unsupported claims, invented citations, invented parameters, or false completion statements. If a higher score requires missing evidence, request the evidence or narrow the claim.

## Output contract

When this scorecard is triggered, return:

- `Target and evidence basis`
- `Overall readiness`
- `Score by dimension`
- `Blocking caps`
- `Highest-leverage repairs`
- `Next thesis repair loop`
- `Rescore conditions`

Also include `当前状态总结` and `下一步行动计划` unless the user explicitly requested only a fragment.
