# 验证记录 · sb-locator-check（2026-12-18）

1. **真实台账核验**：`research/ledger/assertions.md`（25 行）→ 24 行通过，1 处真问题：第 20 行（A-RUN-02）列数=11（应为 9）——derived_from 单元格含未转义 `|`，已如实报告（交研究侧修复，不回改）
2. **非法**：构造违规行（Verified 无 locator / 重复 id / Preliminary 无 derived_from / TBD 带证据 / id 格式错）→ 5 处逐行报错，exit 1
3. **缺失**：文件不存在 → exit 2

修复记录：首版对列数异常行强行按 9 列截断解析，导致 A-RUN-02 误报「status 不在词表」——改为先查列数、异常行跳过细查并明确报告，复测通过。
