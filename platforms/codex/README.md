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
  - `$thesis-writer 扩写第一章，净增 4000 字并自动检索 20 篇可核验文献`
  - `$thesis-writer 根据正文规划配图，数据图用 Python，概念图用图片生成工具`
  - `$thesis-writer 重构国内外研究现状，严格排除作者小论文和未发表结果`
  - `$thesis-writer 合并各章后按最终首次出现顺序重排数字引文，并修复全文缩写定义`

## Notes

- Let the coordinator run a short internal preflight before committing to a role when the request is broad.
- If the material is too long or mixed, compact it into an evidence register or thesis task packet before deep execution.
- If the user provides a checkpoint, memory note, or session log, wake from that artifact first.
- For chapter completion or expansion, freeze scope, baseline, length/reference/figure targets, and the measurement metric before drafting; remeasure before claiming completion.
- Keep internal source labels out of thesis-facing prose and choose each figure's generation route from its evidence type (never forcing one tool for every visual).
- Keep manuscript, user feedback, and internal-register content separate; missing-input and editorial-decision notes never enter thesis files or length counts.
- For cross-section work, create the document package and shared source/claim/citation/term registries. Draft with stable citation keys, then compile references and abbreviation definitions only after the final merge.
- Frontier reasoning settings (e.g., GPT-6.3 Astra extended reasoning, Gemini 4 `thinking_level`, Claude 5 `effort`) are governed natively by the host; see `system/model-adaptation.md` and the optional `profiles/guided.md` overlay when structured self-checking is requested.
- Keep Codex-specific notes out of the root skill body unless they change the thesis reasoning workflow.
