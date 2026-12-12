# Thesis Writer

面向本科、硕士、博士学位论文全流程的写作与审校技能，覆盖**开题报告、中期考核/检查、文献综述、章节起草、数据分析、去机械化润色、配图规划、引文与术语编译、盲审回复、送审前检查与答辩准备**。

当前版本：`1.0.0`

这套技能的重点不是“一次性硬生成整篇论文”，而是按当前最紧迫的问题稳步推进：能直接做的直接交付并完成核验，关键方向未定时先问清一个核心问题再动笔，让长周期论文项目能够跨轮接续而不丢失事实与边界。

## 1.0 的主要更新

- **新增开题报告与中期报告模块（`/proposal`、`/midterm`）：** 基于国内主要高校规范、2025《中华人民共和国学位法》分类培养要求（学术学位与专业学位/实践成果）及理工、人文社科、医科差异设计。开题严守前瞻语气、真实研究方法、作者前期成果隔离与伦理前置核查；中期强制对照开题原定计划核查进度，分级处理题目微调与实质性换题，给出具体纠偏做法与“保主干、砍枝节”保底方案，并配零依赖检查脚本 `scripts/thesis_milestone_check.py`。
- **明确“直接执行”与“先讨论”边界：** 新增 `references/thesis-codesign-discussion.md` 与 `templates/thesis_decisions.md`。要求清楚或用户已委托的任务直接做到位并完成核验；核心问题、主线取舍或主图一句话结论未定时，每轮只问一个最关键的问题并给出 2–3 个选项与利弊。
- **适配 2026 前沿推理模型特性：** 新增 `system/model-adaptation.md` 与可选 `profiles/guided.md`，适配 Gemini 4 (Neon / Carbon)、Claude (Opus 5.5 / Fable 5.2) 与 GPT-6.3 Astra——推理深度由宿主原生控制，支持直接多模态检视导出的 Word/PDF/图件，并按任务只加载所需角色与参考。
- **深化学位论文写作与防返修膨胀工艺：** 新增 `references/thesis-writing-craft.md`，区分证据完备性与正文紧凑度、按功能分配结果与附录、返修优先替换压缩而非段尾叠加、规范讨论展开顺序、中英双语情态标定及英文摘要结构改写。
- **升级多面板配图架构与 A4 印刷实寸检查：** 升级 `references/thesis-figure-planning.md` 与 `templates/thesis_figure_plan.md`，以一句话图级论断驱动多面板互补角色，补充 A4 实寸字号底线、绘图区矩形对齐、图例防遮挡、配对差值视图与定量/显微图像完整性清单。
- **新增逐项数值一致性审计、统计失误速查与检查脚本：** 在 `references/thesis-readiness-audits.md` 中补齐 7 类高频统计失误速查、数据/代码可用性分级与可选独立多视角预审；新增零依赖 `scripts/thesis_consistency_check.py`（支持 `.md / .txt / .tex / .docx`）检查中文/英文自指与术语混用、数值小数位漂移和等价单位混用。
- **升级盲审与导师意见回复工艺：** 新增 `references/thesis-reviewer-response.md` 并更新 `templates/review_reply.md`，将回复动作与实际核验状态分开追踪，规范多位匿名盲审专家互盲隔离、专家漏读时的清晰度信号重构，以及修改稿与回复信的整包同步核查。

## 适用范围与默认边界

- 适用：中文学位论文全流程（开题报告、中期考核/检查、文献综述与研究现状、章节起草与扩写、去机械化润色、配图规划、文档级引文编号与缩写统一、正文/反馈/内部记录三面分流、盲审与导师意见回复、送审前检查、答辩准备）。
- 优先级：学校或学院官方模板 > `GB/T 7713.1-2006`（写作）与 `GB/T 7714-2015`（引用）> 通用学位论文实践。
- 不适用：国际学术期刊投稿与 rebuttal（可使用 `vibe-research`）及普通日常办公写作。

## 直接使用示例

```text
使用 thesis-writer，帮我收窄这个硕士开题题目，按工科标准搭开题报告结构并列出技术路线与备用方案。
使用 thesis-writer，对照我附上的开题报告和当前实验进度，起草一份实事求是的中期进展报告并评估延期风险。
使用 thesis-writer，重构国内外研究现状，严格排除我已发表的小论文，按最终首次出现顺序重排参考文献。
使用 thesis-writer，检查这几章 Word/Markdown 的术语、小数位和单位是否一致，并排查常见统计失误。
使用 thesis-writer，处理这三位匿名盲审专家的意见，区分回复动作与核验状态，保持互盲隔离并逐条定位修改处。
```

也支持直接使用 `/proposal`、`/midterm`、`/scout`、`/analyze`、`/draft`、`/edit`、`/layout`、`/cite`、`/revise`、`/defense` 等任务别名（由 skill 在上下文中识别，不依赖宿主注册命令）。在 Codex 中可用 `$thesis-writer` 显式调用。

## 安装

安装和使用本 skill **无需 Python**；仅在运行可选的本地校验与检查脚本时需要 Python 3.10+。

### 方式一：通过 Claude Code / Codex / Antigravity 等 Agent 自动安装（无需 Python）

直接将下面这句话发给 **Claude Code**、**Codex**、**Antigravity** 或其他具备终端能力的 Agent：

```text
帮我从 https://github.com/RangeKing/thesis-writer.git 安装 thesis-writer skill 到我的技能目录（如 ~/.agents/skills/thesis-writer、~/.claude/skills/thesis-writer 或 ~/.codex/skills/thesis-writer）；如果已安装则更新到最新版本。
```

或使用 `skills` CLI 一键安装（需 Node.js 18+，无需 Python）：

```bash
npx skills add RangeKing/thesis-writer
```

### 方式二：简洁手动安装（无需 Python）

直接克隆到技能目录即可生效：

```bash
git clone https://github.com/RangeKing/thesis-writer.git ~/.agents/skills/thesis-writer
```

后续更新只需一行：

```bash
git -C ~/.agents/skills/thesis-writer pull
```

按你使用的宿主将 `~/.agents/skills/thesis-writer` 替换为对应目录即可：

| 宿主 / Agent | 全局技能目录 | 项目级目录 |
|---|---|---|
| 跨 Agent 通用（推荐） | `~/.agents/skills/thesis-writer` | `.agents/skills/thesis-writer` |
| Antigravity | `~/.agents/skills/thesis-writer` 或 `~/.gemini/config/skills/thesis-writer` | `.agents/skills/thesis-writer` |
| Claude Code | `~/.claude/skills/thesis-writer` | `.claude/skills/thesis-writer` |
| Codex | `~/.codex/skills/thesis-writer` | `.agents/skills/thesis-writer` |

## 角色索引

| 别名 | 角色文件 | 适用任务 |
|---|---|---|
| `/proposal`、`/开题` | `roles/proposal.md` | 选题收窄、开题报告起草与体检、技术路线、伦理与可行性、开题答辩 |
| `/midterm`、`/中期` | `roles/midterm.md` | 中期报告与中期考核、开题计划对照、换题合规说明、滞后纠偏与中期答辩 |
| `/scout`、`/文献` | `roles/scout.md` | 文献检索、文献卡片、国内外研究现状（隔离作者成果）、研究空白提炼 |
| `/analyze`、`/分析` | `roles/analyze.md` | 实验、统计、回归、问卷、案例、仿真分析、统计失误核查与可复现数据图 |
| `/draft`、`/写作` | `roles/draft.md` | 摘要、绪论、方法、结果与讨论、结论、创新点起草及按冻结指标扩写 |
| `/edit`、`/润色` | `roles/edit.md` | 学术化润色、作者声音恢复、去机械化表达、中英文摘要一致性优化 |
| `/layout`、`/排版` | `roles/layout.md` | 目录、页码、题注、图件插入与印刷实寸渲染检查、公式对象、学校模板适配 |
| `/cite`、`/引用` | `roles/cite.md` | GB/T 7714-2015、正文引文整改、稳定引用键与全文首次出现顺序重排 |
| `/revise`、`/盲审` | `roles/revise.md` | 导师/盲审/评阅/预答辩意见分诊、动作与核验状态分离、互盲逐条回复 |
| `/defense`、`/答辩` | `roles/defense.md` | 毕业答辩、开题/中期答辩 PPT 结构、口播讲稿、高频提问与防守策略 |

## 开发、校验与检查脚本（可选，需 Python 3.10+）

```bash
# 全量结构校验、脚本自检与单元测试
python3 scripts/quick_validate.py .
python3 -m unittest discover -s tests -v

# 单项检查脚本（均零外部依赖）
python3 scripts/thesis_milestone_check.py --mode proposal path/to/proposal.md
python3 scripts/thesis_milestone_check.py --mode midterm path/to/midterm.docx
python3 scripts/thesis_consistency_check.py path/to/chapter1.md path/to/chapter4.docx
python3 scripts/thesis_surface_gate.py path/to/chapter.docx
python3 scripts/thesis_requirement_gate.py --help
python3 scripts/thesis_document_pipeline.py examples/document-pipeline/representative_input.json --json --strict
python3 scripts/thesis_docx_smoke_check.py path/to/final.docx
```

更多参考：开题与中期模块调研说明见 [docs/proposal-midterm-research.md](docs/proposal-midterm-research.md)，整体设计依据见 [docs/design-evidence.md](docs/design-evidence.md)，版本变更见 [CHANGELOG.md](CHANGELOG.md)。
