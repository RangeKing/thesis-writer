# Skill Improvement Plan: thesis-writer

## Priority Summary
- **High Priority**: 3 items
- **Medium Priority**: 3 items
- **Low Priority**: 2 items

## High Priority Improvements

### 1. 压缩 frontmatter 描述并标准化 trigger 句式
**File**: `SKILL.md:2-3`  
**Dimension**: Description Quality  
**Impact**: +6 to +8 points

**Current**:
```yaml
name: thesis-writer
description: 面向本科、硕士、博士及其他学位论文写作的多角色协作 Skill。保留论文状态诊断、长任务拆解、文献综述、正文起草、数据/结果分析、学术润色、参考文献整理、导师/评审意见回复、答辩准备和排版建议等完整流程；学校、学院、专业、研究方向、学位层级、语言与格式规范都由用户输入，不预设绑定某一学校或某一专业。只要用户提到“毕业论文、学位论文、本科论文、硕士论文、博士论文、开题、摘要、绪论、综述、方法、结果与讨论、结论、创新点、参考文献、格式、答辩、PPT、讲稿、页码、目录、图表题注、交叉引用、导师意见、盲审意见”等场景，都应优先触发本 Skill；但对于顶刊投稿、cover letter、rebuttal、journal fit 等投稿场景，以及普通邮件、泛办公写作，不要误触发。
```

**Suggested**:
```yaml
name: thesis-writer
description: 本 Skill 用于本科、硕士、博士等学位论文写作协作；当用户提到开题、摘要、综述、正文起草、结果分析、参考文献、格式排版、盲审回复或答辩准备时优先触发；顶刊投稿、cover letter、rebuttal 和普通办公写作不应触发。
```

**Reason**: 保留高价值触发信息，同时把 frontmatter 恢复成“短、准、稳”的入口说明，提升触发清晰度与可维护性。

### 2. 去掉主文档中的重复输出协议，改为引用统一模板
**File**: `SKILL.md:138-175`, `templates/unified_output_protocol.md:1-29`, `system/coordinator.md:83-120`  
**Dimension**: Content Organization  
**Impact**: +4 to +6 points

**Current**:
```markdown
### 每次输出结尾必须包含
- `当前状态总结`
- `下一步行动计划`

### 最终输出前必须做一次清洗
...

### 最终输出前必须做一次格式检查
...
```

**Suggested**:
```markdown
### 输出协议
按需读取并遵守：
- `templates/unified_output_protocol.md`
- `system/guardrails.md`

所有角色共享统一收尾标题、清洗规则和输出顺序；角色文件仅保留本角色特有补充项。
```

**Reason**: 共性规则集中后，主文档更轻，角色文档更稳，后续修改“输出协议”时不会出现三处以上同步维护。

### 3. 把主文档改成更强的命令式文体
**File**: `SKILL.md:21-60`, `system/coordinator.md:1-33`, `roles/draft.md:3-27`  
**Dimension**: Writing Style  
**Impact**: +5 to +7 points

**Current**:
```markdown
当用户出现以下任一场景时，应优先使用本 Skill：
- 想写、改、润色、补全毕业论文或学位论文
...
```

**Suggested**:
```markdown
在以下场景优先触发本 Skill：
- 识别学位论文写作、修改、补全需求
- 识别论文阶段诊断与推进需求
- 识别文献综述、正文起草、结果分析、答辩准备需求
```

**Reason**: 改成“动词 + 对象”的规则式表达后，技能文档更像执行规范，不像产品介绍页，能直接提升 style 分。

## Medium Priority Improvements

### 4. 把“场景 A/B/C”和维护建议迁移出 `SKILL.md`
**File**: `SKILL.md:199-230`, `examples.md`  
**Dimension**: Content Organization  
**Impact**: +2 to +4 points

**Current**:
```markdown
## 使用建议
### 场景 A：先诊断再推进
...
## 维护建议
当前这个 Skill 最适合：
...
```

**Suggested**:
```markdown
## 更多使用场景
详见：`examples.md`

## 维护说明
详见：`README.md` 或独立维护文档
```

**Reason**: 这些内容更适合示例/维护层，而不是技能主入口。

### 5. 清理重复与悬挂引用
**File**: `SKILL.md:188-193`  
**Dimension**: Structural Integrity  
**Impact**: +1 to +2 points

**Current**:
```markdown
- `templates/thesis_status_report.md`
- `templates/evidence_register.md`
- `templates/literature_card.md`
- `templates/thesis_status_report.md`
```

**Suggested**:
```markdown
- `templates/thesis_status_report.md`
- `templates/evidence_register.md`
- `templates/literature_card.md`
- `templates/unified_output_protocol.md`
```

**Reason**: 删除重复项，并把真实复用的统一输出协议补进主入口。

### 6. 统一示例文档的归档位置与命名
**File**: `examples.md`, `references/output_examples.md`  
**Dimension**: Structural Integrity  
**Impact**: +1 to +3 points

**Current**:
- 根目录有 `examples.md`
- `references/` 下有 `output_examples.md`

**Suggested**:
- 方案 A：保留根目录 `examples.md` 作为用户场景示例，`references/output_examples.md` 只保留输出样式示例
- 方案 B：统一迁移到 `references/`，根目录只留索引入口

**Reason**: 目前两类示例都存在，但边界不够显式，长期会增加维护摩擦。

## Low Priority Improvements

### 7. 在角色文档中减少自我设定式开头
**File**: `roles/draft.md:1-6`, 其他 `roles/*.md` 同类段落  
**Dimension**: Writing Style  
**Impact**: +1 to +2 points

**Current**:
```markdown
# Drafter

你现在是 Drafter（主笔）。
```

**Suggested**:
```markdown
# Drafter

负责根据用户提供的主题、材料、章节目标和写作要求起草正文内容。
```

**Reason**: 保留角色定位即可，不必重复“你现在是”的对话式设定。

### 8. 为评分与触发验证建立一条更直接的主入口说明
**File**: `README.md`, `TRIGGER_REVIEW.md`, `evals/evals.json`  
**Dimension**: Content Organization  
**Impact**: +1 to +2 points

**Suggested**:
- 在 `README.md` 增加 “How to validate this skill” 小节
- 指向 `trigger_eval_queries.json`、`evals/evals.json`、`TRIGGER_REVIEW.md`

**Reason**: 目前验证资产已经存在，但从主入口不容易一眼看出验证路径。

## Quick Wins
1. 替换 frontmatter `description` 为 1 句压缩版。
2. 删除 `SKILL.md` 中重复的 `templates/thesis_status_report.md`。
3. 在 `SKILL.md` 模板清单中补上 `templates/unified_output_protocol.md`。
4. 把“场景 A/B/C”改成一句索引，移到 `examples.md`。

## Estimated Time To Complete
- High Priority: 1.5-2.5 hours
- Medium Priority: 1-1.5 hours
- Low Priority: 0.5-1 hour
- **Total**: 3-5 hours

## Expected Score Improvement
- Current: 84.2/100 (B)
- After High Priority: 89-90/100 (B+ to A-)
- After All: 91-92/100 (A-)

## Recommended Order
1. 先改 frontmatter 与主文档去重。
2. 再统一输出协议与角色文体。
3. 最后整理示例、README 与验证入口。
