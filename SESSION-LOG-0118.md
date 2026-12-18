# 夜班会话日志 · 第一段（01:37–02:10）

## 完成
- 8 个新 Skill 按_sb-_规范建成并三类验证通过：sb-seed-repro / sb-stats-digest / sb-claim-audit / sb-paper-triage / sb-failure-log / sb-citation-check / sb-doi-verify / sb-confound-check
- 5 个纯指令 Skill 建成：sb-mechanism-map / sb-todo-split / sb-abstract-split / sb-numbers-extract / sb-session-digest
- 发现并整合并行会话的 sb-* 生态：INDEX.md 登记至 20 项（37/60 行），删除重复索引 README.md
- 修复 4 个 bug：claim-audit「表」子串误匹配、`.csv` 句点切分、doi-check 中文句号卷入、引号碰撞
- 旗舰 neuroai-evidence-loop 冻结在 V2.1（按主公指示停止迭代）

## 决定
- 命名统一走 sb-<域>-<动作>（跟随既有政策，不再自创命名）
- INDEX.md 为唯一菜单（37/60 行），不再维护第二份索引
- 新 Skill 一律自带 validation/ 三类用例；脚本放共享 scripts/ 或 Skill 目录内

## 未决
- 平台安装渠道关闭中（declined），新 Skill 无法上装——待渠道重开或主公人工导入
- sb-paper-triage 的批量模式未做（单篇逐条太慢，见续点）
- sb-claim-audit 白名单机制未做（固定表述可能反复误报）

## 产物
- skills/sb-seed-repro|sb-stats-digest|sb-claim-audit|sb-paper-triage|sb-failure-log|sb-citation-check|sb-doi-verify|sb-confound-check|sb-mechanism-map|sb-todo-split|sb-abstract-split|sb-numbers-extract|sb-session-digest（13 个目录/文件）
- skills/INDEX.md（37 行）、skills/NIGHT-SHIFT-LOG.md（本日志）

## 续点
下一段从「sb-abstract-split 加三机制自动标注」开始：打开 sb-abstract-split.md，在拆分规则第 2 条后加「机制对应」小节，跑一遍验证样例。
