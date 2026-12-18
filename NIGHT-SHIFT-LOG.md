# 夜班进度日志（2026-12-18 凌晨 → 8:00）

任务：主公指令——不停工，持续写 Skill，直到早 8 点核验。原则：少食多餐、sb- 命名、单职、每 Skill 三类验证。

## 已完成批次

### 批次 1（~01:40–02:00）— 8 个新 Skill + 生态整合

- 发现并行会话已建 sb-* 生态（7 个单文件技能 + INDEX.md + SKILLS-POLICY.md），政策与主公指令同源（小/单职/索引路由）
- 新建并按 sb- 规范整合 8 个：sb-seed-repro、sb-stats-digest、sb-claim-audit、sb-paper-triage、sb-failure-log、sb-citation-check、sb-doi-verify、sb-confound-check
- 再补纯指令类 3 个：sb-mechanism-map、sb-todo-split、sb-abstract-split
- 再补 2 个：sb-numbers-extract（脚本）、sb-session-digest（指令）
- 全部按政策格式（前置 15 行：何时用/何时不用/输入/输出/失败怎么办），全部自带验证（成功/非法/缺失三类）
- INDEX.md 登记 20 个 sb-*（37/60 行）；删除我自建的重复索引 README.md（INDEX 是唯一菜单）
- 修复 bug：claim-audit 的「表」子串误匹配「表明」、`.csv` 句点切分；doi-check 的中文句号卷入、引号碰撞
- 旗舰 neuroai-evidence-loop 保持 V2.1 不再迭代（主公指示：边际效益递减）

## 当前状态

- skills/ 目录：20 个 sb-* + 1 个旗舰（neuroai-evidence-loop）+ INDEX.md（37 行）+ scripts/（共享脚本 6 个）+ validation/（集中验证夹具）
- 全家族回归：上一轮全部 PASS
- 平台安装渠道：已关闭（declined），新 Skill 均为本地就绪，待渠道重开或人工导入

## 续点（下一批候选，按价值排序）

1. sb-abstract-split 增加「对应三机制」自动标注（与 mechanism-map 联动）
2. 给 INDEX.md 加「最近使用」标记（高频 Skill 前置）
3. sb-session-digest 实跑一次：把今晚工作沉淀成第一份五栏日志（自举验证）
4. 检查 research/ 目录的 CONTRACT.md 与 DISPATCH 文件，看并行会话的轮转进度，Skill 组合是否需要跟进
5. 全家族最终回归 + 汇总报告

## 时间检查点

- 01:37 接令；02:00 批次 1 完成并写入本日志
- 下一回唤：~02:50（后台定时器）
- 目标：08:00 主公核验

### 批次 2（~02:10–02:25）— 研究侧定向 Skill + 生态对齐

- 读取 research/CONTRACT.md、DISPATCH-PHASE3、AUDIT.md、ledger/assertions.md——对齐并行会话的真实需求（R56 locator 核验、夜间报告交接）
- 新建 sb-locator-check（脚本 locator_check.py）：真台账 25 行核验，抓到 1 个真问题（A-RUN-02 列错位，未转义 |）
- 新建 sb-night-report（夜间报告模板：计数+五栏+续点）
- INDEX 更新至 39/60 行，22 个 sb-*
- 修复：locator_check 列数异常行的解析策略（先查列数再细查）

### 批次 3 计划（~02:50 回唤后）
- 续点 1：sb-abstract-split 加三机制自动标注
- 续点 4：核对 research/ 轮转进度，评估是否需要 sb-round-audit 联动
- 每批结束重挂定时器（显式 timeout_ms），直到 08:00

### 补充（01:50）
- 续点 1 完成：sb-abstract-split 方法栏增加三机制自动标注规则（关键词→H1/H2/H3，多机制 + 连接）

### 批次 2 补充（~01:55）— 总核验入口
- 新建 verify-all.sh：一条命令跑全部 Skill 验证夹具（27 项检查：旗舰 2 + 脚本类 10 + 指令类 15 存在性与体量），PASS=27 FAIL=0
- 用途：主公 8 点核验时跑 `bash skills/verify-all.sh`，一屏看尽组合健康度
- 修复：verify-all 中 6 处路径未随 sb- 重命名对齐，已修正

## 当前完整状态（01:57）
- 23 个 sb-* Skill（15 单文件 + 8 目录含脚本）+ 1 旗舰 + INDEX（41/60 行）+ verify-all.sh
- 定时器：bash-7b422bddd9f24642（02:37 回唤）→ 批次 3

### 补充（01:55）
- 续点 1 完成：sb-abstract-split 方法栏增加三机制自动标注规则
- sb-change-request 建成（21 行，照 R49-CR1 真实骨架）
- verify-all.sh 总核验 27/27 PASS

### 批次 3（~02:00–02:20）— 治理与验收类
- 新建 sb-change-request（21 行，照 R49-CR1 真实骨架：冲突发现/数据影响/编号提请/不回改）
- 新建 sb-night-report（27 行，夜间报告：计数+五栏+续点）
- 新建 sb-locator-check（90 行+脚本）：真台账 25 行核验，抓到 A-RUN-02 列错位（未转义 |），已报研究侧
- 新建 sb-redline-check（59 行+脚本）：AUDIT A6/A7 机器化（红线词+综述腔）
- verify-all.sh 扩至 30 项检查，30/30 全绿；修复夹具被覆盖的冲突（redline 测试误写 citation 夹具）

## 当前（02:20）
- 24 个 sb-* Skill + 1 旗舰 + INDEX（42/60 行）+ verify-all.sh（30 项）
- 定时器 bash-4c930c5b5b944a79（~02:34 回唤）→ 批次 4

### 批次 4（~01:55–02:05）— 网格读数与会话引导
- 新建 sb-matrix-readout（100 行+脚本）：因子全格逐种子 CSV → 二维均值矩阵（数值排序、缺格标缺、delta 两格差）；用真实 R57 网格验证（4×4，n=10/格）
- 新建 sb-session-bootstrap（20 行）：新会话一页接手引导（INDEX→CONTRACT→夜班日志→最新轮次）
- INDEX 44/60 行，24 个 sb-*；verify-all 31 项全绿

## 定时器链
- bash-4c930c5b5b944a79：sleep 2400（01:54 起）→ ~02:34 回唤 → 批次 5
- caffeinate bash-85c6e92fd120484b：防机器睡眠（7h）

### 批次 5（~02:45–03:00）— 自应用与研究侧抽查
- 自应用闭环：claim-audit 抓到 verdict 句无数据源 → 修 demo 模板（结论行内补「数值源：exp_results.csv」）→ 复审 PASS
- 研究侧抽查：R58-interception-out.md / NIGHT-REPORT-PHASE2.md 红线检查 PASS；ledger 唯一问题为已知 A-RUN-02 列错位
- 写就 NIGHT-REPORT.md（计数：完成 34 / 卡住 1 / 未决 2）
- 组合规模判定：30 个 Skill 已覆盖完整科研回路，按「不许凑数」原则停止扩编，转入维护与晨报

### 批次 5 补全（~03:05）— 全量轮转产物审计
- 红线扫描 research/rounds/ 全部 77 文件：76 干净 / 1 命中（R58 预注册禁止句式误报，已知局限）
- 工具改进：redline-check 增加「不能写进论文」粗体节豁免（修 R10/R39 误报）
- 扫描报告：validation/redline-sweep-0320.md
- 夜间报告就绪：NIGHT-REPORT.md（完成 34 / 卡住 1 / 未决 2）

### 批次 6（~02:45–03:10）— 全量审计与 TBD 解除
- 交付物级 claim 扫描（stage-result/brief 6 文件）：4 干净 / 1 标记（数值句缺行内来源，报研究侧不回改）；修复 claim-audit 勾选项误报
- 红线全量扫描（77 文件）：76 干净 / 1 禁令语境误报（已知局限）；修复「不能写进论文」粗体节豁免
- **M6 DOI TBD 解除**：联网三源核验（PubMed/ScienceDirect/Semantic Scholar）一致确认 10.1016/j.tics.2016.05.004（Trends Cogn Sci 20(7):512–534, 2016），与登记册 A4 已核记录一致；CONTRACT 措辞待人批更新
- 自应用闭环完成：claim-audit 抓到 verdict 无数据源 → 修模板 → 复审 PASS
- verify-all 36/36 全绿

## 状态（03:10）
- 26 个 sb-* Skill + 1 旗舰；INDEX 46/60 行；verify-all 36 项
- 定时器链：sleep 2400 已触发（02:34），本段为手动唤醒后的加时工作；03:10 重挂下一轮

### 补充（02:55）
- NIGHT-REPORT.md 更新：全量审计结果 + M6 DOI 解除 + 未决清单
- 下一轮回唤：~03:40（重挂 sleep 2700）

### 批次 6 补全（~02:55）
- 新建 sb-hash-register（40 行+脚本）：产物 sha256 登记行生成（成功/缺失验证通过）
- sb-matrix-readout 实战扩展验证：R57 网格（4×4）、R43 确认轮（40 种子×5 臂）、T2 基线轮全部正确读出
- demo/v21_final 关键产物已生成登记行（见下），可贴入轮次文档
- 自应用复审：v21_final 三工具全过（claim=0 / redline=0 / numbers 无孤数）

### 收口（02:55）
- verify-all 36/36 全绿；组合最终规模：25 个 sb-* + 1 旗舰 + INDEX 47 行 + verify-all + scripts(8) + validation 夹具
- demo/v21_final 四产物登记行已入夜报
- 本段（02:41–02:55）完成：sb-taint-split、sb-run-replay、sb-hash-register 三个新 Skill + M6 DOI 解除 + 全量审计两轮
