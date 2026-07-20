# 文档级代表性回归样例

本目录只包含合成测试材料。题录、数值和作者身份均为回归夹具，不是真实学术来源，不得复制到学位论文。

## 文件

- `representative_input.json`：包含外部文献、作者论文、当前学位论文工作、论断—证据映射、研究现状段落功能、数字引用键和术语注册表。
- `before.md`：集中呈现旧流程可能产生的错误，不是可接受成稿。
- `after.md`：由文档级编译器从结构化输入生成。
- `audit.json`：硬错误、软警告、自动修复、首次引用顺序、去重、来源隔离和术语定义审计。

## 重现

```bash
python3 scripts/thesis_document_pipeline.py \
  examples/document-pipeline/representative_input.json \
  --output examples/document-pipeline/after.md \
  --report examples/document-pipeline/audit.json \
  --strict
```

验收结果必须同时满足：`status=pass`、硬错误为空、作者成果不在研究现状、引用顺序由最终正文派生、未引条目不进入最终文后表、术语在配置分区的真实首次出现处定义。

