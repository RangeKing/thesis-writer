# 更新日志

## 1.0.0 — 2026-12-11

### 新增开题报告与中期报告功能模块
- 新增 `/proposal`（`roles/proposal.md`、`references/thesis-proposal-guide.md`、`templates/thesis_proposal_brief.md`）：覆盖本科、学术型/专业型硕士与博士（含 2025《中华人民共和国学位法》实践成果方向），按理工、人文社科、医科结构与伦理前提适配，严格区分拟开展计划与已有预实验/前期基础，并保存开题原定计划表供中期对照。
- 新增 `/midterm`（`roles/midterm.md`、`references/thesis-midterm-guide.md`、`templates/thesis_midterm_report.md`）：围绕开题原定计划做 5 态进度对照，提供“表述微调 vs 实质性变更”分级提醒（防止隐瞒换题触发考核风险）、具体技术与排期纠偏方案、“保主干、砍枝节”保底方案以及向学位论文终稿的衔接清单。
- 新增零依赖自动检查脚本 `scripts/thesis_milestone_check.py` 与单元测试 `tests/test_thesis_milestone_check.py`，支持 `.md / .txt / .docx` 的开题与中期专项扫描。
- 整理高校规范调研与设计说明：`docs/proposal-midterm-research.md` 与 `docs/design-evidence.md`。

### 同步 `vibe-research` 0.8 工程优化
- **先讨论还是直接执行的清晰边界：** 新增 `references/thesis-codesign-discussion.md` 与 `templates/thesis_decisions.md`，需求清晰或已委托时直接推进到核验交付，核心主线或关键路线未定时每轮只问一个最关键的问题；为全部角色补充明确的完成标准（Definition of Done）。
- **前沿推理模型适配：** 新增 `system/model-adaptation.md` 与可选 `profiles/guided.md`，适配 Gemini 4 (Neon / Carbon)、Claude (Opus 5.5 / Fable 5.2) 与 GPT-6.3 Astra，并更新各平台说明。
- **学位论文正文写作做法：** 新增 `references/thesis-writing-craft.md`，明确证据完备性与正文紧凑度分离、防返修膨胀、结果递进与讨论展开顺序、中英双语情态标定及英文摘要改写。
- **多面板科研配图与 A4 印刷实寸检查：** 升级 `references/thesis-figure-planning.md` 与 `templates/thesis_figure_plan.md`，引入一句话图级论断、10 种互补面板角色、4 种组合图原型、印刷实寸字号底线、绘图区对齐、配对差值视图及定量/显微图像完整性清单。
- **逐项数值一致性审计与检查脚本：** 新增零依赖 `scripts/thesis_consistency_check.py` 与 `tests/test_thesis_consistency_check.py`（支持 `.md / .txt / .tex / .docx`），并在 `references/thesis-readiness-audits.md` 中补齐 7 类高频统计失误速查、数据/代码可用性分级与可选独立多视角送审前审查。
- **盲审与导师意见回复升级：** 新增 `references/thesis-reviewer-response.md` 并更新 `templates/review_reply.md`，将回复动作与核验状态分开追踪，规范多位匿名盲审专家互盲隔离、专家漏读时按正文提示不足来回应并强化路标，以及修改稿与回复信的整包同步核查。
- **语言清理与安装指南：** 清理文档与角色中的生硬黑话与 AI 腔套话，统一为自然中文表达，并在 `README.md` 中提供无需 Python 的一键与手动安装方式。
