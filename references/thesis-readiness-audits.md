# Thesis Readiness Audits

Use this reference when the task is 送审前、盲审前、最终稿、排版包、附录、图表公式一致性、正文引文整改、答辩材料或“是否可以提交”判断.

## Quick Triggers

- 用户要求“送审前检查”“最终稿检查”“能不能提交”“预答辩前再看一遍”
- 任务涉及学校模板、目录、页码、图表题注、公式编号、附录、交叉引用、参考文献或导出 Word/PDF
- 任务涉及导师 / 盲审 / 评阅意见的逐条回复或修改说明
- 答辩 PPT / 讲稿需要证明贡献、创新点、结果和防守点来自论文材料
- 用户要求“论文评分”“完成度”“差距”“能不能送审/盲审/答辩”等 readiness scorecard
- 论文由多章/多段分别生成、移动或合并，需要全局引用重排、作者成果隔离或缩写首次定义复核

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

## Audit 1.5: Contribution Spine And Limitation Triage

在摘要、结论、创新点、讨论深度、答辩主线、修改说明或 readiness scorecard 中，先确认论文是否有可辩护的中心产物：

- 研究问题和学位论文层面的贡献是否可见。
- 核心论文产物是什么：模型、框架、实验/仿真结果、问卷发现、案例解释、设计方案、评价体系或文献综合结论。
- 可信度支撑来自哪里：方法透明度、数据/样本、引用、稳健性、附录、图表公式、学校模板和最终导出检查。
- 局限性属于哪一类：推翻中心论断、限制主材料、影响精度、限制措辞/答辩、仅影响格式/展示。
- 若使用历史数据、旧样本、往年统计或早期问卷支撑现代机制、政策或行业判断，是否完成时间匹配。

若贡献可辩护，输出应先保留贡献，再列封顶项和修复路线。若局限推翻贡献，明确说明不能靠润色、答辩话术或格式修复提分。

## Audit 1.7: Material Classification And Author-Work Isolation

- 用 `templates/source_registry.md` 将材料分为 `external_academic / author_paper / author_prior_work / internal_unpublished / current_thesis_draft / school_rule / data_code_record / unknown`。
- 国内外研究现状只允许 `external_academic`；作者成果即使已经发表也不能转换成外部研究。
- 用姓名、英文名、缩写、ORCID、明确标记成果、题名和高置信共同作者组合识别作者工作；歧义进入作者确认，不静默分类。
- 对作者/内部/当前论文材料记录内容片段和独有数据指纹，检查轻改写、去第一人称或“已有研究表明”伪装。
- 移除污染内容后，重新检查每个研究空白是否仍由外部证据支持；不能保留由作者结果反向构造的空白。

## Audit 2: Citation Adequacy

在检查引用充分性前先读取 requirement contract：若用户/模板规定参考文献总数或新增数，记录 baseline、去重与计入口径、target、verified、integrated-and-cited、delta 和 pass/block。只存在于候选清单或文末、题录未核验、没有正文使用位置的文献不计入达标数；不足时自动回到 `/scout` 主动检索和核验。

- 正文编号、文后条目、图表题注、公式说明、附录和脚注中的引用是否逐一对应。
- 核心论断是否有合适支撑，而不是只靠泛综述或题录相似。
- 文献支撑可分为：直接支撑、部分支撑、背景支撑、限制/相反证据、仅题录待核验。
- 不得编造 DOI、卷期、页码、出版信息或“已读原文”状态。
- 先识别学校要求的 `numeric` 或 `author_year`。无法识别或两制混用时阻塞；不得把作者—年份制强制转换为数字。
- 分章草稿只使用稳定引用键；最终章节和段落顺序确定后，用 `scripts/thesis_document_pipeline.py` 去重并按最终正文首次出现顺序编译顺序编码。
- 去重优先 DOI，其次规范化题名、第一作者和年份；题名高度相似但作者/年份冲突时只发确认警告，不自动合并。
- 检查同一文献跨章复用一个编号、组内升序、连续号压缩、较小编号首次出现不得晚于较大编号。
- 双向核对正文与文后表：缺失键为硬错误，未引条目从最终表移除并留审计记录。任何段落插入、删除或移动后全量重编译。

## Audit 2.5: Claim-Evidence Responsibility And Citation Density

- 用 `templates/claim_evidence_map.md` 记录精确论断、是否需要证据、来源、`direct / indirect / review / background / contrary` 关系、具体支持内容和落点。
- 数据、性能、因果、争议、非常规结论和研究空白必须有相应强度的直接或明确相反证据。
- 基础定义和普通事实不通过主题相关文献堆叠制造“充分感”；确需引用时优先标准、经典来源或高质量综述。
- 多文献承担共识、争议、方法比较、条件差异或重复验证时允许保留，但须说明各自证据角色，并把引文放在对应句子附近。
- 基础概念异常密集、多个论断共享段尾引用束、相邻段重复同一引用集合属于带原因的软警告，不使用僵化统一数量上限。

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

## Audit 3.7: Terminology And Abbreviation Registry

- 用 `templates/terminology_registry.md` 维护中文规范名、英文全称、缩写、别名、允许大小写/连字符、定义分区、首次位置与豁免依据。
- 默认中文摘要、英文摘要和正文是独立定义域；附录按学校规则配置。正文默认格式为 `中文全称（英文全称，缩写）`。
- 全文合并后重新寻找真正首次出现，插入定义、清理后续重复定义并统一别名、大小写、空格和连字符。
- 未注册缩写、先使用后定义、重复定义、同一缩写多全称、同一术语多译名/多缩写属于硬错误；无依据豁免给出警告并要求复核。
- 标题、图题、表题、公式说明或图例先出现缩写时，按学校规则决定当处展开或紧接正文定义；规则不明进入作者确认。

## Audit 4: Figure, Table, Formula, Appendix Consistency

substantial chapter work 先读取 `templates/thesis_figure_plan.md` 与 `references/thesis-figure-planning.md`。对每个图件记录 argumentative job、插入锚点、证据类型、生成路线和状态；数据图必须来自可复现代码与真实输入，精确示意图应可编辑，生成式概念图必须明确为示意且不能冒充观察或定量证据。

- 正文提到的每个图、表、公式、附录、问卷、代码或数据说明都应真实存在。
- 编号、标题、变量名、单位、样本范围、数据来源和正文解释要一致。
- 附录不能只被正文承诺而没有内容；缺失时改为待补或删除正文指向。
- 图表结论不能强于用户提供的数据或分析结果。
- 对最终导出的 Word/PDF 或图片，检查图中文字是否越界、图例/色标是否完整、空白是否异常、题注是否贴近对象、缩放后是否仍可读。

## Audit 4.5: Final Delivered Artifact Smoke Check

当用户提供 `.docx`、PDF、最终图件、答辩 PPT 或明确要求“最终稿 / 送审包 / 盲审包 / 答辩包”时，不要只读源 Markdown、目录或 checkpoint。最终交付物本身可能引入公式对象丢失、题注错位、图表缩放、交叉引用失效、空白异常或内部痕迹残留。

- Word 终稿：检查公式是否为公式对象或来自可渲染 `ctex` 数学源；表格是否是真表格；图是否真实嵌入；交叉引用、目录、页码和题注是否在导出后仍对应。
- PDF 终稿：抽查目录、页码、页眉页脚、图表题注、公式编号、参考文献和附录指向；注意分页后标题孤行、图表断裂和空白异常。
- 图件：检查导出后的边界、文字可读性、留白平衡、图例/单位/色标和正文结论是否一致。
- 内部痕迹：检查路径、文件名、脚本名、命令、checkpoint、task packet、workspace 或“本轮生成”等过程词是否进入 thesis-facing 文本。
- 来源标签隔离：检查“支撑论文”“三篇论文”“所给材料”“用户提供材料”“当前材料包”等获取方式是否误入正文、题注、修改说明或答辩稿；内部映射应转成正式引文、数据集/实验/仿真标识或“本文计算/绘制”。
- 定量要求：可用 `scripts/thesis_requirement_gate.py` 按冻结的 scope/baseline/metric 核对字数、净增量、参考文献数、图件数和内部痕迹；正文篇幅不计已识别的参考文献表，设置文献数量目标时自动检查正文—文末双向对应；机械通过不能替代文献论断核验和图件科学审查。
- 可用 `scripts/thesis_docx_smoke_check.py` 对 `.docx` 做内部 smoke check；对用户输出只汇报论文风险和需复核项，不暴露脚本过程，除非用户明确询问。

## Audit 4.7: Forensic Consistency, Statistical Failure Modes, Data/Code Availability, And Multi-Lens Review

对于完整初稿、实证/实验章节或送审前总检查，在润色措辞前执行确定性的逐项数值与机械一致性检查：

1. **机械一致性扫描：** 对 `.md/.txt/.tex/.docx` 运行 `scripts/thesis_consistency_check.py`（可用 `--term-group NAME=V1|V2` 加入论文专用方法/样本/变量组），排查跨章自指/术语混用、相同数值小数位漂移与等价物理单位混用，逐条回到语境复核后再修改。
2. **算术与边界核对：** 核查分组样本加总是否等于总样本、差值（`均值 - 基线`）与保留率、百分比/概率上下界（`[0, 100]` / `[0, 1]`）、指标恒等式（如 IoU/Dice、宏平均 vs 微平均），以及摘要、结果、讨论与结论的核心数字是否完全一致。
3. **正文与图表一致性：** 核对每一个极值判断（“最高”“始终”“全面优于”）、排序描述和误差棒重叠比较是否与对应表格、图件和源数据一致。
4. **推断单元、泄漏与复现前提：** 核查独立分析单元、训练/验证/测试集隔离、离散度异常（如某组方差近零或过滤后出现重复行）；计划补充实验前先确认现有代码与数据能否复现既有核心数字。
5. **异常分级：** 严格区分 `已证实内部错误`（可由已有材料算术证伪）、`口径歧义`（分母/聚合口径未明）、`来源缺口` 与 `暂不可判定`（需原始数据或作者澄清）。

### 高频统计失误速查（涉及定量表格、检验或图表时核查）

| 失误模式 | 典型信号 | 修复方向 |
|---|---|---|
| **伪重复（Pseudoreplication）** | `n` 按细胞、视野、图片、重复读数计数，而处理施加在动物、患者、样地或批次层 | 在独立实验单元层分析（或改用混合效应/分层模型），透明呈现子样本离散度 |
| **交互推断谬误** | 一组显著、另一组不显著即宣称两组存在显著差异 | 检验交互项或直接比较两组效应量与置信区间 |
| **未校正多重比较** | 同时检验大量结局、指标、时间点或两两比较却选择性报告显著项 | 界定检验族并实施多重校正，或明确区分预设主检验与探索性分析 |
| **依赖结构错配** | 配对、匹配、纵向、区组或聚类数据误用独立样本检验 | 选用与配对/嵌套/重复测量结构匹配的模型或检验 |
| **区间类型混淆** | 把 `置信区间（CI）` 写成个体观测范围，或与 `预测区间` 混用 | 明确区分参数估计不确定性（CI）与未来观测范围（预测区间） |
| **唯显著性论** | 仅凭星号或 `p < 0.05` 下结论，缺效应量、区间与样本量 | 同时报告效应量、不确定性区间、`n` 与精确 `p` 值，区分统计显著与实际意义 |
| **未披露样本剔除** | 异常值或样本在无预设规则下消失 | 注明剔除时机、标准、数量及包含/剔除敏感性结果 |

### 数据与代码可用性分级核查

梳理支撑论文核心结论的数据集与分析代码，按实际获取路径分类（不把“计划上传”写成已公开）：
- `公开仓储`（持久标识/DOI 与许可） / `受控访问`（具名审批机构、申请条件与周期） / `论文内嵌`（附表或附录） / `复用公开数据`（原始持久标识与引文） / `第三方受限`（具名限制与申请途径） / `有理据申请`（须具名伦理、隐私或商业约束，避免空泛“按需提供”）。

### 可选独立多视角送审前预审

当用户要求模拟盲审或送审前深度批判，且宿主支持隔离子代理上下文时：冻结一份不可变审查包（当前文稿、核验锚点与评审边界，不注入预设结论），分别独立运行不同侧重视角（如学科方法/统计视角、结构与贡献视角、规范与取证一致视角），各视角独立落盘后再汇总，并把**共识阻塞项**、**单视角关注项**与**机械一致性发现**分列呈现。宿主不支持隔离子代理时，明确标为 `单线程多视角自查`。

## Audit 5: Clean Thesis-Facing Text

送审稿、修改说明、答辩讲稿、摘要、正文、图表题注和附录说明不得残留：

- 本地路径、文件名、脚本名、命令、工具名
- checkpoint、task packet、workspace、source audit 等内部过程词
- “当前材料包”“本轮生成”“作者侧完成度”之类项目管理痕迹
- 未核验的“已完成”“已全面修改”“格式完全合规”“可送审”

将内部过程改写成正式论文语言，例如“原始数据”“处理后数据表”“附录材料”“问卷条目”“统计输出”，或直接删除。
把内部材料获取标签改写为作者—年份/编号引文、正式数据集、实验/仿真标识、“本文计算”或“本文绘制”。不得把“用户给了几篇论文”当作论文的研究材料来源说明。

同时检查研究现状与正文篇章：普通综述段不得连续采用“介绍研究—短总结—联系本文”；已有成果、尚存问题和本文切入点集中在最后一至两段。对连续同类开头、连续总结结尾、逐段联系本文、机械等长与短句碎片运行 `scripts/chinese_academic_voice_check.py`，输出具体触发位置和修改理由；先修段落功能、信息顺序和论点—证据关系，不做随机同义词替换。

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
- `Document pipeline / author-work isolation blockers`
- `Claim-evidence and citation-density warnings`
- `Terminology / abbreviation blockers`
- `Numerical / parameter provenance blockers`
- `Final artifact smoke-check blockers`
- `Internal trace cleanup`
- `Author input needed`
- `Next action before claiming readiness`
