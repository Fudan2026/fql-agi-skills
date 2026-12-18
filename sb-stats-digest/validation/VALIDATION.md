# 验证记录 · experiment-stats-digest（2026-12-18）

1. **成功**：两个同 schema 结果 CSV → 每组 mean/std/min/max/n 摘要（Markdown + digest.csv），exit 0
2. **非法**：表头不一致 → `FAIL 表头不一致`，exit 1
3. **缺失**：单文件 → `FAIL 至少需要 2 个输入文件`，exit 2；文件不存在 → exit 2
