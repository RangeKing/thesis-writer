# OpenClaw Adapter

OpenClaw should treat `SKILL.md` as the single source of truth and keep orchestration notes here lightweight.

## Recommended invocation

- `使用 thesis-writer，先判断这篇论文目前处于什么阶段`
- `使用 thesis-writer /cite，整改正文引文并给出问题清单`
- `使用 thesis-writer /defense，生成 5 分钟答辩讲稿和高频问答`

## Notes

- 中文自然语言入口应与 slash route 等价，不要求用户切换到英文命令。
- 若用户只说“继续”，优先从 checkpoint、memory 或 session log 恢复。
- 若请求很大，先压缩成任务包，再进入具体角色。
- 缺失证据、去留理由和作者待办只进入反馈或内部登记，不得并入论文正文。
- 宿主能力和前沿模型适配原则见 `system/model-adaptation.md`；需要显式结构化自检时加载 `profiles/guided.md`。
