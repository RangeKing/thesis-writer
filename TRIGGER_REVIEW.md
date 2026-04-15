# Trigger & Routing Review v2

> 本文件记录对 `thesis-writer` 的 trigger / routing 轻量人工验证。

## Review Scope
- `SKILL.md` frontmatter `description`
- `skill.config.json` routes
- `trigger_eval_queries.json`
- `evals/evals.json`

## Review Method
本轮先做轻量静态验证，不跑自动 benchmark：
1. 检查 should_trigger=true 是否被 description 覆盖
2. 检查 should_trigger=false 是否容易误触发
3. 检查命中后会被路由到哪个角色
4. 检查新引入的 checkpoint / task packet / continue 入口是否有对应 eval
5. 记录明显风险与建议

## Findings

### 1. Trigger coverage — Good
当前 description 已覆盖以下核心高频场景：
- 毕业论文 / 学位论文 / 本科论文 / 硕士论文 / 博士论文
- 开题 / 摘要 / 绪论 / 综述 / 方法 / 结果与讨论 / 结论 / 创新点
- 参考文献 / GB/T 7714
- 导师意见 / 盲审 / 答辩 / PPT / 讲稿
- 页码 / 目录 / 图表题注 / 交叉引用
- continue / checkpoint / task packet 形式的长任务续跑

### 2. Routing coverage — Good
`skill.config.json` 当前 routes 对高频角色的覆盖基本合理：
- `/scout` + 文献/检索/综述/研究现状 → scout
- `/analyze` + 数据/分析/计算/模拟/统计/实验/结果 → analyze
- `/draft` + 写作/起草/正文/摘要/结论/绪论 → draft
- `/edit` + 润色/修改/优化/语言/学术化 → edit
- `/layout` + 排版/格式/目录/页码/图表/交叉引用 → layout
- `/cite` + 引用/参考文献/格式化/GB/T 7714 → cite
- `/revise` + 审稿/修改意见/回复/盲审/导师意见 → revise
- `/defense` + 答辩/PPT/讲稿/问答/创新点 → defense

### 3. Managed-harness coverage — Improved
与上一版相比，当前评测样例已补进以下新入口：
- 从 checkpoint 恢复论文状态
- 按 thesis task packet 继续执行最小任务
- 盲审意见与 citation 问题并存时，先 revise 再决定 cite
- 模板不确定时 layout 需要显式保留“以最终模板为准”的边界

### 4. Smoke-test observations — Useful
本轮按真实措辞做了一轮本地 smoke check，得到两个有价值信号：
- “盲审意见 + 正文引用问题” 这类混合 prompt 同时命中 `revise` 和 `cite`，因此已把 `skill.config.json` 中 `revise` 放到 `cite` 前面，和 `system/routing.md` 的冲突优先级保持一致。
- “学校给了旧版模板” 这类 prompt 没有直接命中 layout 关键词，因此已补入 `学校模板`、`旧版模板`、`模板要求` 等关键词。
- “继续这个论文项目，先修正文引文” 这类 prompt 会被裸 `引文` 吸向 `cite`，因此已移除该裸关键词，并把该场景写入 eval，优先保护 coordinator 的恢复逻辑。
- “继续这个论文项目，先改摘要 / 先看结果分析” 这类 prompt 会被 `draft` 的裸 `摘要/结论/创新点` 与 `analyze` 的宽泛分析词吸偏，因此已改成更明确的短语，如 `写摘要`、`摘要重写`、`分析框架`、`数据分析`、`统计分析`、`实验结果`、`回归结果`。
- “结果与讨论” 同时可能带有分析和起草双意图，因此已进一步拆成两条规则：
  - 若用户先要分析框架、机制解释、回归结果或实验结果说明，先 `analyze`
  - 若用户明确要直接起草章节成稿，先 `draft`

### 5. Main strength
这个 skill 现在最大的优点是：
- trigger 描述更通用
- 路由关键词和角色文件边界基本对齐
- 总协调员兜底逻辑清楚
- 证据边界写得比较硬，不容易一路写飞
- 对长项目续跑的入口不再只停留在主 skill 文档，已经进入 trigger/eval 层

## Risks

### Risk A — `/edit` 与 `/revise` 仍可能有边界重叠
例如：
- “导师说我摘要太空，帮我改一下”
这种句子既可能触发 revise，也可能触发 edit。

### Risk B — `/draft` 与总协调员仍可能有边界重叠
例如：
- “帮我写论文提纲并告诉我先写哪一章”
这种任务既包含起草，也包含路径规划。

### Risk C — layout 与普通文档任务仍存在误触发可能
例如：
- “我的简历页码乱了”
当前 description 已写明不要误触发，但边界 eval 仍要继续补。

### Risk D — checkpoint/task packet 关键词仍可能被非论文项目借用
例如：
- “这是普通项目周报的 task packet”
现在已补负例，但仍需要真实 prompt 试跑观察。

### Risk E — 续跑类 prompt 仍可能被更宽泛的局部任务词吸走
例如：
- “继续这个论文项目，先改摘要”
- “继续这个论文项目，先看结果分析”
这类 prompt 已做关键词收缩，但真实产品侧仍需继续观察是否稳定先走 coordinator。

### Risk F — `结果与讨论` 仍是天然双意图场景
例如：
- “我有结果，帮我写结果与讨论”
- “我想把结果分析写成结果与讨论”
这类 prompt 本身就可能同时需要分析与成稿，当前已通过冲突规则和 eval 收敛，但仍应接受 coordinator 兜底判定。

## Recommendations

### Recommendation 1
后续可继续收窄与论文无关的通用词，减少误触发。

### Recommendation 2
后续可继续追加 3 条边界测试：
- 导师意见 + 让你直接改摘要
- 普通 Word 简历排版
- 非论文项目使用 checkpoint / task packet 表达

### Recommendation 3
如果要再向前一步，应跑一轮真实 prompt 验证，重点看：
- 是否真的会优先触发 skill
- 路由是否落到预期角色
- 输出结尾是否稳定带“当前状态总结 / 下一步行动计划”
- 从 checkpoint 恢复时是否真的不重放整段历史

## Current Assessment
当前版本已达到：
- 可触发
- 可路由
- 可维护
- 可续跑
- 可进入真实使用小范围试跑

还未达到：
- 经过真实多轮 prompt 验证的高置信稳定版本

## Next Suggested Step
下一步建议做：
1. 补一轮边界 eval
2. 真实试跑 3–5 条 prompt
3. 根据误触发情况继续收窄 route 关键词
