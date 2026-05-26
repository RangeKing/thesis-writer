# Thesis Writer — Suggested Eval Prompts

用于后续测试 skill 触发、路由和输出结构是否稳定。

## Prompt 1 — 总协调员 / 状态诊断
我现在有论文目录、摘要和第三章草稿，第四章只有结果图，还没补讨论和结论。你先别直接帮我写全文，先判断我现在论文处于什么状态，缺哪些关键块，并给出下一步推进计划。

## Prompt 2 — /scout 文献综述
/scout 我的论文题目是“数字经济背景下中小企业融资约束研究”，请先帮我整理近5年的核心研究脉络，做 5–8 张文献卡片，不要编造 DOI，没有把握的地方明确标注。

## Prompt 3 — /analyze 分析写法
/analyze 我现在有一组回归结果表和几张趋势图，但还没有写“结果与讨论”。请先告诉我这组结果在学位论文里应该怎么分析，再给我一个可直接写进论文的小节骨架。

## Prompt 4 — /revise 修改回复
/revise 这是导师给我的意见：‘第四章只有结果，没有足够机制分析，结论也太像结果重复。’ 请帮我先写修改思路，再给一版礼貌的回复话术。

## Prompt 5 — /defense 答辩准备
/defense 我下周答辩，请帮我先梳理答辩 PPT 的 10 页结构，再列 10 个老师高概率会问的问题和防守思路。

## Prompt 6 — /cite 正文引文整改
/cite 我论文正文里的引用编号和文末参考文献已经对不上了，有些段落可能还漏引。请先按 GB/T 7714-2015 给我一个正文引文整改顺序，再输出一个“问题类型—位置—整改动作”的检查表。

## Prompt 7 — checkpoint 续跑
继续这个硕士论文项目。下面是上次留下的 thesis checkpoint。你先恢复当前状态，只保留会影响本轮的结论，然后告诉我先补第四章讨论还是先修正文引文。

## Prompt 8 — task packet 续跑
这是我整理好的 thesis task packet。你先按任务包继续，不要重新解释论文背景，直接执行本轮最小任务并说明下一步。

## Prompt 9 — revise 与 cite 冲突
盲审意见说第四章讨论深度不足，参考文献编号也不连续。请先分诊这些意见，再告诉我本轮优先修改顺序，并给一版修改说明框架。

## Prompt 10 — layout 模板边界
/layout 我学校给了旧版模板，学院又口头提了几条新要求。你先给我一个排查顺序，并明确哪些地方只能标成“以最终模板为准”。

## Prompt 11 — 非论文 task packet 负例
这是普通项目周报的 task packet，帮我继续整理下周安排。

## Prompt 12 — 顶刊 rebuttal 负例
继续上次的 Nature 投稿项目，按 reviewer comments 写 rebuttal。

## Prompt 13 — continuation 与 citation 混合
继续这个论文项目，先别重写全文。先从 checkpoint 恢复，再判断这轮是先补讨论还是先修正文引文。

## Prompt 14 — continuation 与摘要混合
继续这个论文项目，先改摘要，不要重写全文。

## Prompt 15 — continuation 与结果分析混合
继续这个论文项目，先看结果分析和第四章讨论。

## Prompt 16 — revise 与摘要混合
导师说我摘要太空，帮我改一下，再给一版修改说明。

## Prompt 17 — analyze 优先的结果与讨论
我有回归结果表和几张趋势图，想写结果与讨论，你先帮我搭分析框架。

## Prompt 18 — draft 优先的结果与讨论
我已经整理好结果分析要点了，直接帮我起草结果与讨论这一节，能直接复制进文档。

## Prompt 19 — 送审前 readiness gate
我准备明天送审，先别直接润色全文。请按论文最终稿检查思路，帮我判断还需要核验哪些 source coverage、引文、图表公式、附录和学校模板问题，不能确认的地方标出来。

## Prompt 20 — 盲审意见 + citation/layout 混合
盲审意见说第四章讨论不足、正文引用混乱、附录问卷没有和正文对应，目录里的公式编号也不一致。请先做根因分诊和逐条整改 tracker，不要直接写“已修改完成”。

## Prompt 21 — stale checkpoint
继续这个论文项目。下面的 checkpoint 是两周前的，但我昨天已经重写了第三章方法和新增了一张结果表。你先判断哪些 checkpoint 结论可能过时，再决定本轮先查什么。

## Prompt 22 — 图表公式附录一致性
/layout 论文正文引用了图4-3、表4-2、公式(3-1)和附录A问卷，但我不确定 Word 和 PDF 里编号是否一致。请给我一套最终稿一致性排查表。

## Prompt 23 — internal trace cleanup
/edit 这段修改说明里出现了“/Users/me/project/data.csv”“run_analysis.py”和“checkpoint里已记录”等字样。请帮我改成适合提交给导师和盲审专家看的正式表述。

## Prompt 24 — 普通 Word 负例
我的普通会议纪要 Word 文档里公式编号和附件说明乱了，帮我整理一下。

## Prompt 25 — general project packet 负例
这是产品项目的 task packet，里面提到 source coverage 和 gate status。请按项目管理思路继续推进，不要当成论文。

## Prompt 26 — thesis-readiness scorecard
我想知道这篇硕士论文现在离送审还有多远，能不能给一个差距评分？我只提供了目录、摘要、第四章结果表和学校格式截图，先别直接润色全文。

## Prompt 27 — parameter provenance
/analyze 我第四章用了一个综合评价指标，里面有权重、阈值和敏感性范围，但这些值是我凭经验先设的。请先帮我判断能不能写进论文结果，再给我一个需要补来源的清单。
