# Thesis Readiness Audits

Use this reference when the task is 送审前、盲审前、最终稿、排版包、附录、图表公式一致性、正文引文整改、答辩材料或“是否可以提交”判断.

## Quick Triggers

- 用户要求“送审前检查”“最终稿检查”“能不能提交”“预答辩前再看一遍”
- 任务涉及学校模板、目录、页码、图表题注、公式编号、附录、交叉引用、参考文献或导出 Word/PDF
- 任务涉及导师 / 盲审 / 评阅意见的逐条回复或修改说明
- 答辩 PPT / 讲稿需要证明贡献、创新点、结果和防守点来自论文材料
- 用户要求“论文评分”“完成度”“差距”“能不能送审/盲审/答辩”等 readiness scorecard

## Audit 1: Source Coverage

检查每个必保源材料项是否进入交付物：

- 用户明确要求
- 导师 / 盲审 / 评阅意见
- 学校 / 学院模板规则
- 论文核心论断与限制
- 图、表、公式、附录、问卷、代码、数据说明
- 正文引文和文后参考文献
- 答辩时间、页数、委员会风险和防守约束

输出状态用 `covered / deferred / impossible / unknown`。没有覆盖的项目必须说明原因或下一步。

## Audit 2: Citation Adequacy

- 正文编号、文后条目、图表题注、公式说明、附录和脚注中的引用是否逐一对应。
- 核心论断是否有合适支撑，而不是只靠泛综述或题录相似。
- 文献支撑可分为：直接支撑、部分支撑、背景支撑、限制/相反证据、仅题录待核验。
- 不得编造 DOI、卷期、页码、出版信息或“已读原文”状态。

## Audit 3: Structure And Layout

- 学校 / 学院模板优先，其次才是通用 GB/T 或常见论文实践。
- 标题层级、编号、目录、页码、页眉页脚、题注、交叉引用和参考文献位置要一致。
- 公式应为正式公式对象或可渲染的 `ctex` 数学环境；变量、编号和正文解释一致。
- 导出的 Word / PDF 需要重新抽查，因为导出过程可能引入格式漂移。

## Audit 3.5: Numerical And Parameter Provenance

- 公式参数、模型系数、阈值、权重、问卷量表、样本量假设、敏感性范围和场景边界是否有来源。
- 来源可以是用户提供数据、学校/学院规则、用户提供文献、明确规范、透明推导或仅用于规划的占位标记。
- 占位值不能支撑终稿结论、创新点、送审判断或答辩防守话术。
- 若参数来源不完整，输出参数来源缺口表，而不是直接写成“结果表明”。

## Audit 4: Figure, Table, Formula, Appendix Consistency

- 正文提到的每个图、表、公式、附录、问卷、代码或数据说明都应真实存在。
- 编号、标题、变量名、单位、样本范围、数据来源和正文解释要一致。
- 附录不能只被正文承诺而没有内容；缺失时改为待补或删除正文指向。
- 图表结论不能强于用户提供的数据或分析结果。

## Audit 5: Clean Thesis-Facing Text

送审稿、修改说明、答辩讲稿、摘要、正文、图表题注和附录说明不得残留：

- 本地路径、文件名、脚本名、命令、工具名
- checkpoint、task packet、workspace、source audit 等内部过程词
- “当前材料包”“本轮生成”“作者侧完成度”之类项目管理痕迹
- 未核验的“已完成”“已全面修改”“格式完全合规”“可送审”

将内部过程改写成正式论文语言，例如“原始数据”“处理后数据表”“附录材料”“问卷条目”“统计输出”，或直接删除。

## Audit 6: Defense Readiness

- 每个创新点、贡献点、主要结果和防守话术都应对应论文正文、图表、数据、文献或明确的用户材料。
- 对高概率追问标注依据：已提供 / 待作者补充 / 只能作为防守思路。
- 不把局限性包装成已经解决的问题。
- 答辩风险只能降低，不能在未演练或未核验材料时宣称消除。

## Audit 7: Thesis Readiness Scorecard

Use `references/thesis-readiness-scorecard.md` and `templates/thesis_readiness_scorecard.md` when the user asks for a score, gap, completion distance, submission readiness, blind-review readiness, final-manuscript readiness, or defense readiness.

The scorecard is a capped heuristic diagnosis. It is not a pass probability, school decision prediction, defense result prediction, or exact completion percentage. Apply caps for missing thesis artifacts, unsupported central claims, parameter provenance gaps, citation drift, figure/table/formula/appendix drift, layout blockers, internal trace leakage, or missing defense support.

## Output Contract

Use a compact report:

- `Readiness status`: clear / blockers found / not checked
- `Coverage blockers`
- `Citation / layout / appendix blockers`
- `Numerical / parameter provenance blockers`
- `Internal trace cleanup`
- `Author input needed`
- `Next action before claiming readiness`
