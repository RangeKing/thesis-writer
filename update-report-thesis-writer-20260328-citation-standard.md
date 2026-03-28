# Skill Update Report: thesis-writer citation standard sync

## Summary
- **Skill**: `thesis-writer`
- **Applied On**: 2026-03-28
- **Branch**: `codex/skill-quality-refresh`
- **Version**: `0.4.1` -> `0.4.2`

## Goal
将用户提供的参考文献格式标准正式写入 skill，使 `/cite` 在执行正文引文整改和参考文献整理时遵循：
- 用户提供的学校 / 学院格式标准优先
- 无额外冲突时按 `GB/T 7714-2015` 执行
- 参考文献表置于正文后并另起页
- 顺序编码制与著者-出版年制分别按对应规则排序

## Files Modified
- `SKILL.md`
- `roles/cite.md`
- `README.md`
- `manifest.json`
- `system/coordinator.md`
- `system/routing.md`
- `templates/citation_rectification_report.md`

## Changes Applied
- 在 `SKILL.md` 中加入 citation 规则补充
- 在 `roles/cite.md` 中补入默认规则和六类文献著录格式
- 在 `README.md` 中补入引用标准摘要
- 在 `system/coordinator.md` 中同步“用户标准优先”原则
- 在 `system/routing.md` 中补充“按学校模板或指定标准整改正文引文”的路由说明
- 在 `templates/citation_rectification_report.md` 中加入排序规则和格式速查

## Verification Results
- `manifest.json` 解析通过
- `skill.config.json` 解析通过
- 版本号已同步到 `0.4.2`
- citation 相关文档中的关键规则已统一为 `GB/T 7714-2015`

## Notes
- 本次更新是 citation 标准同步，不涉及对具体论文正文的逐条实改
- 一旦提供正文片段和参考文献列表，即可按新模板直接执行整改
