# 文档级机制修改前后对比

本对比使用 `examples/document-pipeline/` 中的合成回归材料，不引用真实论文。修改前样本故意汇集旧流程缺陷；修改后正文由 `scripts/thesis_document_pipeline.py` 实际生成，审计结果见 `audit.json`。

| 维度 | 修改前 | 修改后 | 控制规则 / 模块 |
|---|---|---|---|
| 参考文献编号 | 章内直接写 `[2-6]`、`[5][2][4]`，同一文献变体占两个编号，编号 8 跳号 | 草稿用稳定键；最终依正文首次出现生成 `[1]`、`[1-3]`、`[2]`、`[3]`、`[4]`；题名变体合并，未引条目不进文后表 | `citation-and-evidence-management.md`；`deduplicate_references`、`render_document` |
| 基础概念引用 | “CFD 和 PINNs 已成为重要研究方向[2-6]”，一个低信息量句子堆 5 篇 | 基础路线差异只由一篇合成综述承担 `[1]`；多篇证据只保留在真正的共识/争议句 | `claim_evidence_map.md`；`BASIC_CLAIM_DENSE_CITATIONS` 软警告 |
| 研究现状结构 | 连续“已有研究—这表明/因此—为本文提供/奠定基础”，每段独立小结 | 普通段分别承担概念比较、共识、争议；最后两段才集中写已有成果、尚存问题和本文切入点 | `research_status_plan.md`；`PREMATURE_THESIS_LINK`、`RESEARCH_SYNTHESIS_*` gate |
| 作者小论文隔离 | 把作者论文的“误差降低 18.6%”伪装成“已有研究表明” | 研究现状完全不出现作者方法、数据或结论；作者论文只在“前期研究基础”以 `[4]` 明确归位，当前论文新增工作另列 | `source_registry.md`；作者身份匹配、source class、内容/独有事实指纹检查 |
| 段落开头与结尾 | 相邻段都以“已有研究”开头，以“这表明/因此/由此可见/为本文”收束 | 分别从方法差异、跨方法共识、结论分歧进入；段尾自然停在证据责任、适用条件或证据缺口 | `chinese-academic-human-voice.md`；`repeated_opening_pattern_run`、`repeated_summary_closure_run`、`repeated_thesis_linking` |
| 英文缩写首次定义 | 先使用 `CFD`、`PINNs`，后补定义；另一章又重复定义且大小写不一 | 正文首次出现直接生成“计算流体动力学（computational fluid dynamics，CFD）”“物理信息神经网络（physics-informed neural networks，PINNs）”；后续只用规范缩写 | `terminology_registry.md`；`normalize_terms` |
| 嵌套术语 | `CFD-DEM`、`CFD—DEM` 和 `CFD–DEM` 混用，短缩写可能污染长术语定义 | 统一为“计算流体动力学—离散元法（computational fluid dynamics–discrete element method，CFD–DEM）”，并通过两遍编译避免 `CFD` 二次改写 | 术语优先级、定义折叠和 `special_positions` 策略 |

## 修改后代表性结构

1. 第一普通段定义术语并用一篇来源支持路线差异。
2. 第二普通段概括跨方法共识，三篇来源分别承担综述、直接验证和边界证据，因此保留 `[1-3]`。
3. 第三普通段把支持结果 `[2]` 与相反边界结果 `[3]` 放到各自句子附近。
4. 倒数第二段只综合外部研究的已有成果与证据缺口。
5. 最后一段把本文问题与该缺口对应，不提前写当前论文结果。
6. “前期研究基础”和“当前学位论文新增工作”分别承载作者旧成果与本论文新增工作。

修改后的段落并非通过随机更换开头或句长获得差异，而是因为各段承担的论证功能、证据关系和收束位置不同。

