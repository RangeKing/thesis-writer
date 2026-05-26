# Thesis Writer

面向本科、硕士、博士学位论文任务的托管式写作 Skill。

当前版本：`0.6.0`

这套 skill 的重点不是“一次性生成整篇论文”，而是把中文学位论文任务稳定地组织成可继续推进的工作流：先诊断，再拆包，再路由执行，再验证收尾。

## 适用范围

- 中文学位论文写作与修改
- 论文状态诊断与推进计划
- 文献综述、章节起草、结果分析
- 正文引文整改与参考文献规范化
- 送审/盲审/导师意见处理
- 送审前、最终稿、附录、图表公式和引用一致性检查
- 答辩提纲、讲稿、问答与防守点

默认边界：
- 优先中文学位论文
- 学校模板优先于通用规范
- 写作规范默认参考 `GB/T 7713.1-2006`
- 引用规范默认参考 `GB/T 7714-2015`
- 顶刊投稿、cover letter、rebuttal、普通办公写作不属于本 skill

## 核心架构

- `SKILL.md`
  主 skill 入口。定义 thesis harness、控制操作、路由、恢复与验证契约。
- `system/`
  协调器、路由规则、硬约束。负责“什么时候先诊断、什么时候先恢复、什么时候必须拆解”。
- `roles/`
  八个执行角色：`scout`、`analyze`、`draft`、`edit`、`layout`、`cite`、`revise`、`defense`。
- `templates/`
  诊断、证据压缩、引文整改、修改说明，以及新增的 task packet / checkpoint / memory / session log。
- `references/`
  输出示例、送审/最终稿 readiness audit、readiness scorecard 与补充参考，不把大段示例塞回主 skill。
- `agents/openai.yaml`
  Codex UI 元数据。
- `platforms/`
  Codex、Claude Code、OpenClaw 的薄适配说明。

## 默认工作方式

1. 先做短预检：阶段、瓶颈、证据、路由、交付物、上下文风险。
2. 若是续写项目，优先从 checkpoint 或 memory 恢复。
3. 若请求过大或混杂，先压缩成 task packet。
4. 再进入最窄的角色执行。
5. 输出前做真实性、source coverage、gate 和规范边界校验。
6. 对论文评分、送审差距、参数来源和答辩准备度保持启发式诊断边界，不把分数写成通过率或完成百分比。
7. 结尾保留 `当前状态总结` 与 `下一步行动计划`。

## 角色索引

- `/scout`
  文献检索、研究现状、研究空白、文献卡片。
- `/analyze`
  实验、统计、回归、问卷、案例、仿真结果分析。
- `/draft`
  摘要、绪论、方法、结果讨论、结论、创新点起草。
- `/edit`
  学术化改写、逻辑收束、AI 腔压缩、术语统一。
- `/layout`
  目录、页码、题注、图表、交叉引用、模板适配。
- `/cite`
  GB/T 7714-2015、正文引文整改、条目和编号一致性检查。
- `/revise`
  导师/评阅/盲审意见、修改说明、逐条回复。
- `/defense`
  答辩提纲、讲稿、问答、防守点。

## 新增耐久工作流模板

- `templates/thesis_task_packet.md`
  适合大任务拆包、长材料压缩、跨角色交接。
- `templates/thesis_checkpoint.md`
  适合跨轮继续同一论文项目。
- `templates/thesis_memory.md`
  适合沉淀可复用约束、已验证做法和禁区。
- `templates/thesis_session_log.md`
  适合长任务的追加式记录。

## 验证入口

- `trigger_eval_queries.json`
  检查高频触发词和边界词。
- `evals/evals.json`
  检查默认协调员与各角色路由是否覆盖。
- `TRIGGER_REVIEW.md`
  查看人工触发复核结果。
- `quality-report-thesis-writer.md`
  查看上轮质量评估结论。
- `improvement-plan-thesis-writer.md`
  查看上一轮改进建议与已关闭项。

## 维护原则

- 主 `SKILL.md` 保持入口化，不回退成说明书。
- 详细模板与示例放到 `templates/` 和 `references/`。
- 平台差异放在 `platforms/`，不分叉主逻辑。
- 若新增角色或控制操作，优先同步 `manifest.json`、`skill.config.json` 和对应模板。
