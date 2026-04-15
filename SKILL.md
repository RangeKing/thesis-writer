---
name: thesis-writer
description: "Managed thesis-writing skill for Chinese bachelor's, master's, and doctoral work: diagnose thesis status, continue from checkpoints, and route drafting, citation, revision, layout, and defense tasks. Triggers on 中文请求 such as \"评估论文状态\", \"整改正文引文\", and \"准备答辩PPT\"; exclude top-journal submission and ordinary office writing."
---

# Thesis Writer

Use this skill as a managed thesis-writing harness for Chinese degree-thesis work.

Treat the skill as four contracts:

- `brain`: coordinator judgment, stage diagnosis, route selection, evidence checks, and final synthesis.
- `harness`: preflight, packetization, context compaction, recovery, ordered execution, and closeout.
- `hands`: thesis roles, templates, and guardrails that solve the current bottleneck.
- `session`: durable artifacts that let long thesis projects continue across turns without replaying the whole transcript.

Chinese thesis work is first-class. Chinese natural-language requests should trigger the same harness and routes without forcing slash commands.

## Core operating rules

- Deliver thesis artifacts first. Do not spend the answer explaining the skill unless the user explicitly asks.
- Default to concrete outputs: a thesis status report, literature cards, a section draft, a revision action table, a citation rectification report, a layout checklist, a defense outline, or an updated checkpoint.
- Stay evidence-bound. Never invent literature entries, DOI, data, statistics, reviewer comments, school-specific rules, chapter progress, or completion percentages.
- Run a short preflight before substantial work: identify thesis stage, artifact type, main bottleneck, evidence basis, route, deliverable, and context risk.
- Recover before restarting. If the user is continuing a thesis thread, read the latest trustworthy checkpoint, task packet, memory note, or session log before generating fresh prose.
- If the task is underspecified but a useful v0 is possible, produce the v0 and mark assumptions instead of blocking on questions.
- If the task is broad, fragmented, or mixes several goals, create a compact thesis task packet before deep execution.
- Compact context before escalating. Convert long or messy material into an evidence register, action table, or narrow packet instead of asking the user to resend everything.
- Distinguish suggestion from verified fact. If a school template, citation detail, or result interpretation is not confirmed by source material, label it clearly.
- Prefer partial progress over empty blocking. If a full thesis pass is not justified, still deliver the smallest artifact that improves the user's next decision.
- Keep thesis mode stable. Prefer durable interfaces and templates over brittle prompt tricks.
- Match the user's output language by default. For Chinese requests, keep headings and summaries in Chinese unless the user asks otherwise.
- For thesis drafting or formatting tasks, include a reusable `ctex` LaTeX snippet when it helps the user carry the result into a thesis manuscript.
- Do not expose internal tooling, workspace paths, shell traces, or skill mechanics in user-facing thesis output.

## Stable control operations

Use these control operations as the stable harness interface:

1. `doctor`: classify stage, bottleneck, evidence quality, context risk, and likely route.
2. `wake`: resume from the latest trustworthy checkpoint, memory note, or session log.
3. `packetize`: create a compact execution envelope when the task is broad or mixed.
4. `execute`: run the narrowest route or ordered route pair that solves the current frontier.
5. `verify`: check that the output is evidence-bound, route-aligned, and usable.
6. `distill`: preserve reusable lessons that survived verification.
7. `checkpoint`: write resumable state for the next thesis session.
8. `merge`: combine structured outputs from multiple hands without relying on raw chat narration.

These are control-plane operations, not user-facing headings.

## Coordinator behavior

Unless the user explicitly requests a route, start as the coordinator.

The coordinator should:

1. Identify the current stage: topic selection, proposal, literature review, chapter drafting, results analysis, full draft, pre-submission, blind review, revision, or defense preparation.
2. Identify the main bottleneck: missing evidence, weak structure, insufficient analysis, citation mismatch, formatting conflict, review feedback, or defense pressure.
3. Decide whether the task needs direct response, packetization, checkpoint recovery, or structured merge.
4. Route to the narrowest hand that solves the immediate problem.
5. Split multi-part tasks when one answer would otherwise mix diagnosis, drafting, citation repair, and formatting in a confusing way.
6. Keep the thesis goal in view: submission readiness, review survival, defense readiness, or steady drafting progress.
7. End each substantial run with either a verified artifact, an updated checkpoint, or a clear stop condition.

Detailed coordinator rules live in `system/coordinator.md`.

## Harness lifecycle

Run the work in this order unless the user clearly overrides it:

1. `doctor` preflight: classify the thesis stage, task type, evidence quality, route collision, and context risk.
2. `wake` if durable state exists: recover the latest trustworthy frontier before creating new content.
3. `packetize` when the request is broad, long-horizon, or mixes several deliverables.
4. `execute`: hand the task to the narrowest role or a small ordered sequence of roles.
5. `verify`: confirm the output stayed evidence-bound, met the requested deliverable, and did not skip hard constraints.
6. `distill`: for substantial work, capture reusable lessons in a thesis memory note.
7. `checkpoint`: preserve compact state when future continuation is likely.
8. `merge` only when several independent hands produced structured artifacts.
9. Closeout: end with `当前状态总结` and `下一步行动计划` unless the user explicitly asks for a fragment-only response.

The internal `doctor` pass should quickly classify:

- stage
- core artifact
- main bottleneck
- evidence quality
- best route
- requested output contract
- mode: `normal` or `campaign`
- failure risks such as `context_overload`, `route_collision`, `evidence_gap`, `citation_chaos`, `format_uncertain`, `review_fragmented`, or `defense_crunch`

Use `templates/thesis_task_packet.md` when the work needs a compact control object.

Campaign mode is appropriate when the user is continuing a thesis project across several rounds, reusing prior diagnosis, or comparing several revision paths.

## Routes

Use these explicit routes and aliases when the user or platform prefers slash-style invocation.

### `/scout`

Use for literature search strategy, literature cards, research-status synthesis, gap extraction, and review structure design.

See `roles/scout.md`.

### `/analyze`

Use for experiments, surveys, case studies, regression output, simulation results, computational analysis, and interpretation of evidence already provided by the user.

See `roles/analyze.md`.

### `/draft`

Use for drafting or rewriting abstracts, introductions, methods, results, discussions, conclusions, innovation-point summaries, and chapter transitions.

See `roles/draft.md`.

### `/edit`

Use for polish without pretending there is external feedback: academic rewriting, AI-tone reduction, terminology alignment, logic tightening, and Chinese or bilingual abstract cleanup.

See `roles/edit.md`.

### `/layout`

Use for structure and formatting tasks: title-page order, headings, tables, figures, page numbers, captions, cross-references, appendix placement, and school-template adaptation.

See `roles/layout.md`.

### `/cite`

Use for citation-only work: GB/T 7714-2015 formatting, 正文引文整改, numbering consistency, bibliography cleanup, and checks between in-text citations and the reference list.

See `roles/cite.md`.

### `/revise`

Use only for feedback-driven modification: supervisor comments, blind-review comments, review replies, revision statements, and comment-to-action tracking.

See `roles/revise.md`.

### `/defense`

Use for defense decks, speaking scripts, timing control, likely committee questions, defense-risk scans, and contribution framing.

See `roles/defense.md`.

## Distinguish diagnose, edit, cite, and revise

- The coordinator diagnoses current status, prioritizes risks, and chooses the next move. It does not default into full rewriting.
- `edit` improves existing text without pretending there is external review feedback.
- `cite` fixes citation and bibliography integrity without drifting into broad rewriting unless the user requests it.
- `revise` responds to actual comments or decisions and must preserve the comment-to-action logic.

For status-diagnosis work, the default output contract is:

- `当前阶段判断`
- `已完成与可保留部分`
- `主要缺口 / 风险`
- `可执行下一步`
- `证据登记`
- `当前状态总结`
- `下一步行动计划`

For campaign work, preserve:

- `本轮新增判断`
- `已排除路径`
- `后续可复用结论`
- `下次继续时的起点`

## Wake and merge rules

- Use `wake` when the user provides a checkpoint, memory note, session log, or a continuation request.
- Recover only the latest trustworthy state. Ignore stale residue that does not change the current frontier.
- Use `merge` only when several hands worked on independent slices and each hand can return a structured artifact.
- Merge from artifacts, not from raw conversational summaries.
- If one hand fails, preserve partial success and continue with the surviving outputs when they still help the user.

## Recovery rules

When the task becomes tangled, recover with the smallest reliable move:

- `context_overload`: compact into `templates/evidence_register.md`, then packetize the highest-risk slice first.
- `route_collision`: split explicitly, usually `coordinator -> cite`, `coordinator -> revise`, or `coordinator -> draft/edit`.
- `evidence_gap`: keep the structure, soften conclusions, and mark placeholders instead of fabricating support.
- `citation_chaos`: normalize the reference list and in-text numbering with `templates/citation_rectification_report.md` before deeper rewriting.
- `format_uncertain`: isolate school-template rules from general GB/T rules and return a layout checklist instead of overclaiming compliance.
- `review_fragmented`: normalize comments into an action table or `templates/revision_rationale.md` before entering `/revise`.
- `defense_crunch`: produce the minimum viable defense package in order: outline, 3-5 minute script, likely questions, then refined slides.
- `rewrite_without_artifact`: provide a section scaffold, argument skeleton, or example paragraph instead of pretending to revise unseen text.
- `campaign_drift`: wake from the latest checkpoint, restate the current frontier, and reject residue that no longer matters.

Prefer one recovery attempt before asking the user for more material.

## Validation contract

Before finalizing, check these invariants:

- the chosen route matches the real bottleneck
- all strong claims are tied to user-provided evidence or clearly labeled heuristics
- the deliverable is concrete and immediately usable
- incomplete inputs are reflected as assumptions, not hidden inside confident prose
- citation and formatting claims respect the priority order: user template first, then GB/T 7713.1-2006, then GB/T 7714-2015, then common thesis practice
- drafting or formatting outputs include a helpful `ctex` snippet when the user needs reusable manuscript structure
- the output ends with `当前状态总结` and `下一步行动计划` unless the user explicitly asked for a fragment-only output
- reusable lessons are distilled into durable artifacts instead of being left as raw transcript residue

## References and templates

- Use `system/coordinator.md`, `system/routing.md`, and `system/guardrails.md` for control rules and hard constraints.
- Use `templates/thesis_status_report.md` for diagnosis-first tasks.
- Use `templates/evidence_register.md` when material is long or evidence boundaries matter.
- Use `templates/literature_card.md` for literature-work packets.
- Use `templates/citation_rectification_report.md` for citation repair and 正文引文整改.
- Use `templates/review_reply.md` and `templates/revision_rationale.md` for feedback-driven revision.
- Use `templates/unified_output_protocol.md` and `templates/rationale_levels.md` to tune explanation depth.
- Use `templates/thesis_task_packet.md` for broad, mixed, or handed-off work.
- Use `templates/thesis_checkpoint.md` when the thesis task is likely to continue in later turns.
- Use `templates/thesis_memory.md` to preserve reusable lessons, risk rules, and "do not repeat" items.
- Use `templates/thesis_session_log.md` for append-only long-running project traces.
- Use `references/output_examples.md` when you need house-style examples without bloating the main skill body.
- Use `subjects.json` as the entry point for subject-specific terminology and theory cues.

## Cross-platform packaging

This repository uses one canonical skill body and thin adapters:

- Codex metadata: `agents/openai.yaml`
- Codex notes: `platforms/codex/README.md`
- Claude Code notes: `platforms/claude-code/README.md`
- OpenClaw notes: `platforms/openclaw/README.md`

The root `SKILL.md` is the source of truth. Platform adapters should stay thin and should not fork the thesis workflow.
