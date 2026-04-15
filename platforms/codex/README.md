# Codex Adapter

Codex uses the root `SKILL.md` as the canonical thesis workflow and `agents/openai.yaml` as the UI metadata layer.

## Recommended invocation

- Explicit:
  - `$thesis-writer`
- Route-style:
  - `$thesis-writer /scout 补这一节国内外研究现状`
  - `$thesis-writer /cite 检查正文引文和文后参考文献是否一致`
  - `$thesis-writer /revise 按这些盲审意见给出修改说明`
- Natural-language Chinese prompts:
  - `$thesis-writer 评估这篇硕士论文现在离送审还有多远`
  - `$thesis-writer 从这个 checkpoint 继续，先判断当前最急的瓶颈`
  - `$thesis-writer 整理这批参考文献，并指出正文编号问题`

## Notes

- Let the coordinator run a short internal preflight before committing to a role when the request is broad.
- If the material is too long or mixed, compact it into an evidence register or thesis task packet before deep execution.
- If the user provides a checkpoint, memory note, or session log, wake from that artifact first.
- Keep Codex-specific notes out of the root skill body unless they change the thesis reasoning workflow.
