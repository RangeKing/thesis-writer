## 任务包信息

- 任务名称：
- 用户当前目标：
- 本轮最小交付物：
- 推荐执行路由：
- 建议执行顺序：
- source_of_truth：
- context_budget：low / medium / high
- rationalization_pressure：low / medium / high
- stale_checkpoint_check：无需 / 已检查 / 可能过时
- readiness_scorecard：not_requested / requested / completed / provisional
- requirement_contract：not_required / frozen / provisional / blocked / passed
- figure_plan：not_required / planned / provisional / blocked / verified
- document_pipeline：not_required / registries_missing / draft_keys_ready / merged / compiled / blocked / passed
- output_surface：not_required / provisional / separated / blocked
- milestone_stage：not_applicable / proposal / midterm / final_thesis

## 论文上下文

- 学校 / 学院：
- 学位层级：
- 专业 / 研究方向：
- 语言与格式要求：
- 当前论文阶段：

## 当前瓶颈

- 主瓶颈：
- 影响范围：
- 若本轮不处理的风险：

## 已有证据

- 用户已提供材料：
- 已确认事实：
- 可直接复用文本 / 数据 / 条目：
- 已确认数值 / 参数 / 量表 / 权重 / 阈值：
- 需进一步核验内容：

## Source Coverage

| 源材料项 | 必须进入的交付位置 | 覆盖状态 | 处理说明 |
|----------|--------------------|----------|----------|
| 用户明确要求 |  | covered / deferred / impossible / unknown |  |
| 导师 / 盲审 / 评阅意见 |  | covered / deferred / impossible / unknown |  |
| 学校 / 学院模板规则 |  | covered / deferred / impossible / unknown |  |
| 论文核心论断 |  | covered / deferred / impossible / unknown |  |
| 图 / 表 / 公式 / 附录 |  | covered / deferred / impossible / unknown |  |
| 正文引文 / 参考文献 |  | covered / deferred / impossible / unknown |  |
| 数值 / 参数 / 量表 / 权重 / 阈值 |  | covered / deferred / impossible / unknown |  |
| 答辩约束 |  | covered / deferred / impossible / unknown |  |

## Quantitative Requirement Contract

- scope：
- baseline artifact：
- length metric：Word 字数 / CJK 字符 / 非空白字符 / 其他
- minimum total length：
- minimum added length：
- minimum total verified references：
- minimum added verified-and-cited references：
- planned / required figures：
- format requirements：
- measurement command or method：
- target / actual / delta / pass：
- unmet items that block completion wording：

## Thesis-facing Provenance

- internal labels and acquisition notes：
- formal citation / dataset / experiment / simulation mapping：
- source-label leak scan：not_checked / clear / blocked

## Output Surface Separation

- register：`templates/thesis_output_surface_register.md`
- manuscript items：
- user-feedback items：
- internal-register items：
- missing evidence / rejected values / author actions routed outside manuscript：
- scientific limitations independently justified for manuscript：
- thesis-surface scan：not_run / clear / blocked
- derived Markdown/Word/PDF rebuilt after fixes：not_required / pending / complete

## Document-level registries

- citation style and evidence：numeric / author_year / mixed / unresolved
- stable citation-key registry：missing / partial / complete
- DOI/title-author-year deduplication：not_run / clear / conflicts
- claim-evidence map：missing / partial / complete
- author identity and source registry：missing / partial / complete / author_confirmation_needed
- research-status paragraph plan：not_required / missing / planned / verified
- terminology/abbreviation registry：missing / partial / complete / conflict
- definition partitions：zh_abstract / en_abstract / body / appendix
- final merge order frozen：yes / no
- final document compile/audit：not_run / pass / blocked

## Figure Plan

- plan path or artifact：`templates/thesis_figure_plan.md`
- visual candidates and justified count：
- data/result figures -> reproducible code route：
- exact schematics -> editable vector route：
- conceptual illustrations -> available image-generation tool + scientific review：
- observed/source images -> supplied or licensed source：
- generated / inserted / verified / deferred counts：
- zero-figure rationale, if applicable：

## Gate Status

- root_cause：
  - required：true / false
  - likely_source：evidence / claim / method_data / parameter_provenance / citation / figure_table_appendix / structure / prose / unknown
  - checked_before_drafting：true / false
- quality：
  - required：true / false
  - checks：
- coverage：
  - required：true / false
  - missing_items：
- safety：
  - required：true / false
  - blockers：
- readiness_score：
  - required：true / false
  - evidence_basis：complete_thesis / thesis_only / partial_artifact / verbal_summary
  - confidence：high / medium / low
  - cap_applied：
- transition：
  - required：true / false
  - next_step：

## 执行边界

- 不得编造事项：
- 数值 / 参数来源边界：
- 篇幅 / 文献 / 图件统计口径：
- 内部来源标签与 thesis-facing 来源映射：
- output-surface boundary：正文 / 用户反馈 / 内部登记
- 本轮暂不处理事项：
- 若模板与通用规范冲突，以何者为准：
- author_input_needed：
- document-level hard errors blocking final output：

## 输出要求

- 目标输出格式：
- manuscript artifact 与 feedback artifact 是否分开：
- 是否需要修改点与理由：
- 是否需要 `ctex` 片段：
- 收尾必须包含：
  - 当前状态总结
  - 下一步行动计划

## 下轮恢复提示

- 下次继续时先读：
- 下次优先处理：
