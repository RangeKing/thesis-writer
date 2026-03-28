# Trigger & Routing Review v1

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
4. 记录明显风险与建议

## Findings

### 1. Trigger coverage — Good
当前 description 已覆盖以下核心高频场景：
- 毕业论文 / 学位论文 / 本科论文 / 硕士论文 / 博士论文
- 开题 / 摘要 / 绪论 / 综述 / 方法 / 结果与讨论 / 结论 / 创新点
- 参考文献 / GB/T 7714
- 导师意见 / 盲审 / 答辩 / PPT / 讲稿
- 页码 / 目录 / 图表题注 / 交叉引用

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

### 3. Main strength
这个 skill 现在最大的优点是：
- trigger 描述更通用
- 路由关键词和角色文件边界基本对齐
- 总协调员兜底逻辑清楚
- 证据边界写得比较硬，不容易一路写飞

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

## Recommendations

### Recommendation 1
后续可继续收窄与论文无关的通用词，减少误触发。

### Recommendation 2
后续可增加 3 条边界测试：
- 导师意见 + 让你直接改摘要
- 普通 Word 简历排版
- 非论文类文献格式整理

### Recommendation 3
如果要再向前一步，应跑一轮真实 prompt 验证，重点看：
- 是否真的会优先触发 skill
- 路由是否落到预期角色
- 输出结尾是否稳定带“当前状态总结 / 下一步行动计划”

## Current Assessment
当前版本已达到：
- 可触发
- 可路由
- 可维护
- 可进入真实使用小范围试跑

还未达到：
- 经过真实多轮 prompt 验证的高置信稳定版本

## Next Suggested Step
下一步建议做：
1. 补一轮边界 eval
2. 真实试跑 3–5 条 prompt
3. 根据误触发情况继续收窄 route 关键词
