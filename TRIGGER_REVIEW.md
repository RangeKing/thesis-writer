# Trigger & Routing Review v4

> 本文件记录对 `thesis-writer` 的 trigger / routing 轻量人工验证。

## Review Scope
- `SKILL.md` frontmatter `description`
- `skill.config.json` routes
- `trigger_eval_queries.json`
- `evals/evals.json`

## Review Method
本轮同时做静态、确定性和隔离配对验证：
1. 检查 should_trigger=true 是否被 description 覆盖
2. 检查 should_trigger=false 是否容易误触发
3. 检查命中后会被路由到哪个角色
4. 检查文档级引用、来源、研究现状与术语入口是否有对应 eval
5. 运行 `quick_validate.py`、24 个回归测试和代表性严格编译
6. 用任务前冻结 skill 与当前 skill 各运行两个合成 eval，并做独立 grader 和盲比
7. 记录明显风险、负反馈和仍需真实材料验证的边界

## Findings

### 1. Trigger coverage — Good
当前 description 已覆盖以下核心高频场景：
- 毕业论文 / 学位论文 / 本科论文 / 硕士论文 / 博士论文
- 开题 / 摘要 / 绪论 / 综述 / 方法 / 结果与讨论 / 结论 / 创新点
- 参考文献 / GB/T 7714
- 导师意见 / 盲审 / 答辩 / PPT / 讲稿
- 页码 / 目录 / 图表题注 / 交叉引用
- continue / checkpoint / task packet 形式的长任务续跑
- 完成/扩写章节、篇幅或净增字数硬指标、自动补充参考文献
- 学位论文配图规划、数据图/概念图/可编辑示意图生成与 Word/PDF 插入
- 清理“支撑论文/三篇论文/材料包”等内部来源标签
- 文档合并后的参考文献重新编号、题录去重和作者—年份制保留
- 国内外研究现状、作者小论文隔离、前期基础与当前论文新增工作边界
- 缩写首次定义、术语注册、图题/标题等特殊位置处理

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
- 研究现状只消费外部文献，并在末尾集中完成 existing / gap / entry
- 数字引文只在全文合并后按首次出现编号
- 作者已发表成果仍按 author work 处理，unknown 来源进入作者确认
- 中文摘要、英文摘要和正文按配置分别定义缩写

### 4. Document-pipeline regression — Passed within synthetic scope

- `python3 scripts/quick_validate.py`：通过
- `python3 -m unittest discover -s tests -v`：24/24 通过
- 代表性文档包严格编译：0 个硬错误、0 个警告
- 当前 skill 配对 grader：22/22；冻结基线：21/22
- eval 49 的正文单独盲比由冻结基线获胜，暴露当前样例合成材料警示不完整；该警示已在评测后修复并加入回归断言
- eval 46 的三产物盲比由当前 skill 获胜，主要优势是论断—证据、来源去向和作者确认审计更可追溯

以上结果只有每个条件一次合成运行；不能外推为真实长论文质量、真实文献匹配、学校模板合规或稳定性能提升。

### 5. Smoke-test observations — Useful
本轮按真实措辞做了一轮本地 smoke check，得到两个有价值信号：
- “盲审意见 + 正文引用问题” 这类混合 prompt 同时命中 `revise` 和 `cite`，因此已把 `skill.config.json` 中 `revise` 放到 `cite` 前面，和 `system/routing.md` 的冲突优先级保持一致。
- “学校给了旧版模板” 这类 prompt 没有直接命中 layout 关键词，因此已补入 `学校模板`、`旧版模板`、`模板要求` 等关键词。
- “继续这个论文项目，先修正文引文” 这类 prompt 会被裸 `引文` 吸向 `cite`，因此已移除该裸关键词，并把该场景写入 eval，优先保护 coordinator 的恢复逻辑。
- “继续这个论文项目，先改摘要 / 先看结果分析” 这类 prompt 会被 `draft` 的裸 `摘要/结论/创新点` 与 `analyze` 的宽泛分析词吸偏，因此已改成更明确的短语，如 `写摘要`、`摘要重写`、`分析框架`、`数据分析`、`统计分析`、`实验结果`、`回归结果`。
- “结果与讨论” 同时可能带有分析和起草双意图，因此已进一步拆成两条规则：
  - 若用户先要分析框架、机制解释、回归结果或实验结果说明，先 `analyze`
  - 若用户明确要直接起草章节成稿，先 `draft`

### 6. Main strength
这个 skill 现在最大的优点是：
- trigger 描述更通用
- 路由关键词和角色文件边界基本对齐
- 总协调员兜底逻辑清楚
- 证据边界写得比较硬，不容易一路写飞
- 对长项目续跑的入口不再只停留在主 skill 文档，已经进入 trigger/eval 层
- 对章节篇幅、文献数量和图件不再只做定性建议，已经进入 requirement gate、角色路由和可执行脚本
- 对配图任务按证据类型选择生成路线，避免用生成式图片代替数据结果
- 对跨章节引用、来源、论断和缩写状态有统一注册与终稿重编译入口
- 对作者成果泄漏和研究空白反向构造有硬 gate，不再只靠文风提示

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

### Risk G — 合成夹具通过不证明真实论断—文献蕴含

当前代表性输入已经登记每篇材料支持什么，验证的是映射、编号和隔离是否保持，不是对真实全文的独立语义核验。

### Risk H — 作者身份与术语仍有人工确认边界

重名、复杂共同作者关系、多学科译名和学校特殊缩写规则不能可靠自动裁决；这些情况必须保留为 author confirmation。

## Recommendations

### Recommendation 1
后续可继续收窄与论文无关的通用词，减少误触发。

### Recommendation 2
后续可继续追加 3 条边界测试：
- 导师意见 + 让你直接改摘要
- 普通 Word 简历排版
- 非论文项目使用 checkpoint / task packet 表达

### Recommendation 3
如果要再向前一步，应在得到授权和真实材料后跑一轮真实长文验证，重点看：
- 是否真的会优先触发 skill
- 路由是否落到预期角色
- 输出结尾是否稳定带“当前状态总结 / 下一步行动计划”
- 从 checkpoint 恢复时是否真的不重放整段历史
- 段落大规模移动后引用和术语是否在真实 5–10 章文档中闭合
- 作者成果名单、ORCID 和共同作者组合是否能正确隔离
- 学校 Word 模板、图表、公式和最终 PDF 渲染是否仍符合规则

## Current Assessment
当前版本已达到：
- 可触发
- 可路由
- 可维护
- 可续跑
- 可执行文档级引用、证据、来源与术语机械审计
- 可进入有作者复核的真实使用小范围试跑

还未达到：
- 经过真实文献、真实长论文、多轮编辑和学校 Word/PDF 模板验证的高置信稳定版本

## Next Suggested Step
下一步建议做：
1. 用可核验全文增加含故意错配论断—证据的语义评测
2. 用真实作者成果清单和一份 5–10 章草稿试跑来源隔离与全局重编译
3. 用实际学校模板完成 Word/PDF 渲染验收
4. 重复每个配对条件并记录真实 token/tool-call 数据后，再讨论稳定性或效率
