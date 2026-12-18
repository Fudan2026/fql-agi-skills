# sb-locator-check

**何时用**：断言台账（`research/ledger/assertions.md`，Markdown 管道表）写入或升级后，要核验「Verified 有 locator / Preliminary 有 derived_from / TBD 未带证据 / id 格式与唯一性」时——即 R56 式核验的自动化。
**何时不用**：断言内容本身对不对（需要读原文，locator 只保证「指得到」）；台账以外的自由文本。
**输入**：断言台账 Markdown（管道表，9 列：id/claim/premise/counter_form/locator/status/derived_from/asof/by）。
**输出**：逐行核验报告——id 格式/重复、status 词表、Verified 缺 locator、Preliminary 缺 derived_from、TBD 带证据、asof 格式。
**失败怎么办**：文件缺失 → exit 2；表头不对或无数据行 → 报错并给出实际表头。

## 实现

```bash
python3 scripts/locator_check.py research/ledger/assertions.md
```

- status 允许括号后缀（如「Verified（否证）」「Verified（数据质量）」），取主词校验
- 退出码：0 全过；1 有违规（逐行列出）；2 用法/文件缺失

## 纪律

1. 本工具是**台账结构核验**，不证明 locator 指向的内容为真——「指得到」与「说得对」是两回事。
2. 核出违规按 AUDIT 的 A3 口径处理：TBD 误升格 → 回滚 + 席位记违规。
