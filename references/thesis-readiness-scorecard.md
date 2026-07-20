# Thesis Readiness Scorecard

Use this reference when the user asks for a thesis score, completion gap, distance to submission, blind-review readiness, defense readiness, or a target-requirement progress check.

## Purpose and limits

The scorecard turns a thesis-readiness assessment into a structured gap artifact. It helps the user decide what to fix next and which route should handle the fix.

The score is not a pass probability, school decision prediction, defense result prediction, or exact completion percentage. It is a heuristic diagnosis of visible gaps under the materials currently available.

The score is a calibration tool for repair loops, not encouragement. A useful low score protects the user from false readiness. Smooth prose, complete filenames, or a clean-looking package cannot compensate for unsupported claims, missing appendix content, broken citations, formula drift, or uninspected final exports.

Before listing blockers, identify the strongest defensible thesis contribution. The scorecard should not collapse a thesis into formatting, citation, missingness, or limitation inventory when the user still has a real core thesis product. Treat citations, methods transparency, appendix coverage, final exports, and uncertainty as confidence architecture around the contribution. If a limitation truly overturns the core contribution, name it as a cap; if it only restricts wording, precision, scope, or timing, keep the contribution visible and lower the relevant dimension.

Do not use the score to hide uncertainty. If the thesis text, school template, figures, tables, appendices, references, supervisor comments, or defense materials are incomplete, mark confidence as low or provisional and apply the relevant cap.

## Score bands and calibration

Calibrate every score against these bands for the stated target state: proposal, submission, blind review, final manuscript, school-template package, or defense.

| Band | Meaning |
|---|---|
| 0-49 | Not ready. Core artifact, evidence, methods, citations, or thesis structure is missing or unreliable. Do not submit or defend from this state. |
| 50-64 | Major repair. A thesis shape exists, but serious evidence, method, citation, structure, format, or defense gaps remain. |
| 65-79 | Focused repair. The project is usable for targeted revision, but one or more material blockers still prevent confident submission, blind review, finalization, or defense use. |
| 80-89 | Near ready for the stated target after final checks. Expect supervisor, blind-review, format, or defense comments unless the listed blockers are resolved. |
| 90-99 | Very strong and rare. Complete inspectable artifacts are available, final exports have been checked, and only minor residual issues remain. |
| 100 | Reserved for a near-perfect thesis package where a strict supervisor or blind reviewer would struggle to find meaningful issues. Treat any computed 100 as a signal to re-audit before reporting it. |

Calibration rules:

- Most partial theses, fluent AI-rewritten chapters, and package-only checks should honestly land below 80 on first scoring.
- When uncertain between adjacent scores or bands, report the lower one.
- Always state the band meaning next to the number.
- Do not raise a score between iterations unless a specific blocker was fixed and freshly verified.
- Scores at or above 90/100 require complete inspectable artifacts, no fatal or major unresolved flaw, final Word/PDF or delivered-file checks where applicable, and an explicit list of remaining minor issues.

## Mandatory triggers

Run this scorecard when any of the following is true:

- the user asks for a score, rating, readiness index, completion gap, or "还差多少"
- the user asks whether the thesis can be submitted, sent to blind review, finalized, defended, or used for graduation
- the user asks what to fix first to reach submission, blind-review, final-manuscript, or defense requirements
- a task packet or external goal includes a target score, stop condition, or readiness objective

## Evidence basis and confidence

Classify what was actually inspected:

- `complete_final_package`: main text, references, figures/tables, formulas, appendices, target requirements, and final Word/PDF or defense exports were available.
- `complete_thesis`: main text, references, figures/tables, formulas, appendices, and target requirements were available, but final exports were not fully inspected.
- `thesis_only`: thesis text was available, but some package, template, appendix, export, or defense materials were missing.
- `partial_artifact`: only selected sections, a table/figure set, a checkpoint, or comments were available.
- `verbal_summary`: no inspectable thesis artifact was available.

Set confidence:

- `high`: complete final package or enough source artifacts, target requirements, and final exports were inspected.
- `medium`: thesis text is available, but package, template, appendix, export, or defense checks are incomplete.
- `low`: only partial artifacts, old checkpoints, screenshots, or verbal summaries were available.

## Conservative scoring defaults

- Award points only for inspected evidence. Plausible but unseen strengths do not count.
- If a dimension cannot be inspected, score it at no more than 40% of its maximum and mark it provisional.
- Strong prose affects only the writing dimension. It does not repair weak evidence, invented support, missing references, broken cross-references, or formula/object drift.
- A fatal flaw caps the total below 60 until fixed and rechecked.
- A major unresolved flaw caps the total below 80 unless the output clearly explains why it does not block the stated target.
- Package cleanliness is an entry check, not proof of readiness.

## Scoring dimensions

Use a 100-point score. Award points only for inspectable evidence.

| Dimension | Points | What to check |
|---|---:|---|
| Topic fit, research question and thesis-level contribution | 12 | Degree-level scope, clear question, non-inflated contribution |
| Literature positioning and citation adequacy | 12 | Core literature, claim-evidence responsibility, final-order citation integrity, author-work isolation, missing fields |
| Methods, data, formulas and parameter provenance | 16 | Data basis, method transparency, formula variables, sourced parameters, sensitivity or uncertainty needs |
| Results, discussion depth and claim calibration | 14 | Results support conclusions, discussion explains mechanisms and boundaries |
| Structure, chapter logic and academic writing quality | 10 | Chapter roles, research-status synthesis position, transitions, coherent argument, non-template thesis expression, terminology consistency |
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
- Central contribution collapsed into a limitation, formatting, citation, or missing-material checklist without identifying the thesis-level product: cap at 75 until reframed.
- Limitations were not triaged before a global readiness downgrade: cap confidence at medium and cap at 80.
- Historical, old-period, or legacy materials are paired with modern indicators, current policy, platform data, or mechanism claims without temporal alignment: cap at 70 for claims depending on that link.
- Serious methods opacity, unclear data basis, missing formula definitions, or non-reproducible analysis basis: cap at 65.
- Figure, table, equation, appendix, or citation drift affecting key claims: cap at 70.
- Missing or clearly inadequate citation coverage for core thesis claims: cap at 75.
- Numeric citations are not compiled from final first appearance, one work has multiple numbers, different works are wrongly merged, or body/bibliography entries do not reconcile: cap at 70 until the document-level citation audit passes.
- Author papers, author prior results, internal unpublished results, or current-thesis findings appear in domestic/foreign research status, including through light paraphrase or anonymous “已有研究” wording: cap at 60 until removed and the research gap is re-supported by external literature.
- Research-status gaps are constructed from author/current results rather than external evidence, or provenance remains `unknown`: cap at 60 for literature positioning and submission readiness.
- Non-exempt abbreviations remain unregistered, are used before definition, have conflicting full names/translations, or chapter-local definitions disagree after merge: cap at 75 until the document-level term audit passes.
- Research status repeatedly closes ordinary paragraphs by linking them to the thesis and does not end with distinct existing-results, gap, and thesis-entry synthesis: cap at 75 for structure and academic writing quality.
- An explicit user/template chapter length, added-length, verified-reference, or figure requirement is unmet or was measured with an unfrozen scope/metric: cap at 64 for that target and do not call the chapter complete.
- A science/engineering/empirical chapter with multiple visualizable core relationships has no figure plan, no generated/inserted figures, and no defensible not-applicable rationale: cap at 75.
- Readiness score based mainly on package presence, word count, or formatting appearance rather than thesis evidence and final artifact checks: cap at 75.
- School-template, Word/PDF export, or final-layout blocker: cap at 80.
- Formula-bearing Word final稿 has formula-like text but no verified equation objects and no clean `ctex` source fallback: cap at 80.
- Internal trace leakage, local filenames, scripts, commands, or checkpoint residue in thesis-facing text: cap at 80.
- Internal acquisition labels such as supporting paper, three supplied papers, material bundle, or user-provided material appear in thesis-facing prose/captions: cap at 70 until replaced by formal scholarly provenance.
- Missing defense package support for claimed innovations or likely Q&A: cap at 85 for defense readiness.
- Final Word/PDF, rendered figures, tables, appendices, or defense slides were not inspected when the target is final submission or defense: cap confidence at medium and cap at 85.
- A multi-section final manuscript has not run the citation/source/claim/term document pipeline after its last insert, delete, move, or merge: cap confidence at medium and cap at 85.

Caps do not imply the thesis is weak overall; they identify why it is not yet credible for the stated target state.

## High-score gates

Before reporting 90/100 or higher, verify all of the following:

- The evidence basis is `complete_final_package` or a clearly equivalent inspected bundle.
- No fatal or major blocker remains in methods, data, claims, citations, figures/tables/formulas, appendices, school-template compliance, or defense support.
- Final Word/PDF exports or delivered slides were inspected when they are part of the target state.
- Formula-bearing Word outputs contain proper equation objects, or the user has a clean `ctex` math source that will render correctly in the final pipeline.
- Final-order citation audit passes, body and bibliography reconcile, and author-year manuscripts were not converted to numeric style.
- Domestic/foreign research status contains only verified external academic sources; author work and current-thesis results are isolated and the resulting gaps remain externally supported.
- Document-level terminology audit passes for configured abstract/body/appendix partitions, with no unresolved first-use or translation conflict.
- The remaining issues are listed as minor, bounded, and not score-limiting for the stated target.

If any high-score gate is unchecked, do not report 90+. Lower the score or mark the score provisional with an active cap.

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
- `Score band meaning`
- `Score by dimension`
- `Blocking caps`
- `High-score gates` when score is near or above 90
- `Blockers to the next band`
- `Path to higher bands`
- `Highest-leverage repairs`
- `Next thesis repair loop`
- `Rescore conditions`

Also include `当前状态总结` and `下一步行动计划` unless the user explicitly requested only a fragment.
