# 验证记录 · paper-relevance-triage（2026-12-18）

1. **成功**：3 条合规分诊记录（核心相关/边缘/不相关各一）→ PASS，exit 0
2. **非法**：三重违规（核心相关 tags=none / verdict「强相关」不在词表 / 不相关 reason 为空）→ 逐条报错，exit 1
3. **缺失**：文件不存在 → exit 2
