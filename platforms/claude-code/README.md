# Claude Code Adapter

Use the root `SKILL.md` as the canonical thesis workflow. This adapter only records Claude Code specific invocation habits.

## Recommended invocation

- `$thesis-writer 继续这个论文项目，先从 checkpoint 恢复`
- `$thesis-writer /draft 根据这些结果起草结果与讨论`
- `$thesis-writer /layout 检查目录、页码和题注格式`

## Notes

- Keep the coordinator in charge when the request mixes diagnosis, drafting, citation, and formatting.
- Prefer restoring from `templates/thesis_checkpoint.md` or `templates/thesis_memory.md` instead of replaying the whole chat.
- If a task is too broad, packetize it first with `templates/thesis_task_packet.md`.
- Route missing-evidence explanations and author actions to feedback/internal registers, not to the thesis manuscript.
- Leave reasoning depth to host `effort` controls and load only the active role plus required references; see `system/model-adaptation.md` and optional `profiles/guided.md`.
