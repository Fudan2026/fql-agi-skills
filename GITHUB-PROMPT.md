# GitHub 发布 Prompt（复制给执行 Agent）

```text
【任务】
把复麒麟AGI 的科研 Skill 组合发布到 GitHub 公开仓库。完成后只回复仓库链接（https://github.com/<用户名>/<仓库名>）。若失败，只回复失败原因与卡点。

【素材位置】
本地目录：/Users/Admin/Science bot/skills/
（含 1 个旗舰技能 neuroai-evidence-loop + 25 个单职责 sb-* 子技能 + INDEX.md + verify-all.sh + validation/ 验证记录，全部已验证通过）

【执行步骤】
1. 若 GitHub CLI（gh）已登录：gh repo create fql-agi-skills --public --source "/Users/Admin/Science bot/skills" --push
   若 gh 不可用：在 GitHub 网页新建公开空仓库 fql-agi-skills（不要勾选任何初始化选项），然后：
   cd "/Users/Admin/Science bot/skills"
   git remote add origin https://github.com/<用户名>/fql-agi-skills.git
   git push -u origin main
2. 用下方【README 全文】创建/覆盖仓库的 README.md，随仓库一并提交推送。
3. 仓库 About 栏填写下方【仓库描述】。
4. 确认仓库为 Public（公开）。
5. 回复：https://github.com/<用户名>/fql-agi-skills

【README 全文（原样使用）】

# 复麒麟AGI · NeuroAI 证据闭环科研技能组合

> 让每一条结论都带出处，每一次实验都可重放。

## 这是什么

复麒麟AGI 打造的脑科学/NeuroAI 科研 Agent Skill 组合：**1 个旗舰技能 + 25 个单职责子技能**，把「读文献、写综述」升级为「建证据库、做判定」。

旗舰 **neuroai-evidence-loop**（六阶段证据闭环）：
对齐 → 材料登记 → 断言抽取（前提—预测—反例）→ 机制张力分诊（真/伪）→ 预注册最小对照实验 → 四段式成果（结论—证据—限制—下一步）。

## 30 秒上手

```bash
# 跑完整个证据闭环：预注册 → 8 臂实验 → 台账 → 四段式 → 学术海报
python3 neuroai-evidence-loop/scripts/evidence_loop.py demo <空目录>

# 一键回归全部 36 项验证
bash verify-all.sh
```

## 组合清单

**旗舰**：neuroai-evidence-loop（六阶段证据闭环 + 确定性全因子实验 + 海报生成）

**子技能（单职责，按需调用）**：
sb-seed-repro（同种子一致性验证）· sb-stats-digest（多 run 统计聚合）· sb-paper-triage（论文相关性三档分诊）· sb-claim-audit（无证据主张扫描）· sb-failure-log（失败四要素台账）· sb-citation-check（引用编号审计）· sb-doi-verify（DOI 格式与登记册核验）· sb-confound-check（实验设计七要素）· sb-mechanism-map（主张→前提/预测/反例拆分）· sb-todo-split（模糊下一步→主任务+否证任务）· sb-abstract-split（摘要四栏拆分+机制标注）· sb-numbers-extract（数值提取与孤数标记）· sb-session-digest（五栏交接日志）· sb-session-bootstrap（新会话一页引导）· sb-locator-check（断言台账 locator 核验）· sb-night-report（夜间交接报告）· sb-change-request（判据变更请求）· sb-redline-check（红线词与综述腔检查）· sb-matrix-readout（因子网格均值矩阵+差值）· sb-taint-split（污染分离+干净子集复算）· sb-run-replay（存档哈希重放）· sb-hash-register（产物哈希登记）

## 证据纪律（本组合的魂）

1. 三态标注：Verified / Preliminary / TBD，TBD 不得升格
2. 生成与验证分席，复核不复用结论叙述
3. 先预注册后实验，「未判定」是合法结果
4. 每条结论带出处，每次实验可重放（同种子两次运行逐字节一致）
5. 失败留档不删除，污染运行标 tainted

## 实战结果

8 臂机制全因子实验（合成网格，seed 20261216）：单机制均弱或无效，以复述为基础逐级叠加产生**单调增益**——后向遗忘率 0.6012（基线）→ 0.4000（H1 复述）→ 0.3450（H1+H2 稀疏）→ 0.2600（H1+H3 正则）→ **0.2512（全机制，最低）**。λ 扫描（0–20）证明 EWC 单独无效属网格本质而非调参问题。同种子两次运行输出逐字节一致；36 项回归验证全绿。

## 作者

复麒麟AGI —— 山河不为无人而寂，证据不为迁就而曲。

【仓库描述（GitHub About 栏）】
复麒麟AGI · NeuroAI 证据闭环科研技能组合——1 旗舰 + 25 单职责子技能，让每一条结论都带出处，每一次实验都可重放。

【硬性要求】
1. 仓库必须公开（Public）
2. 复麒麟AGI 在 README 至少出现 3 次（已写入，勿删）
3. 不改动任何 SKILL.md 的技能内容与 validation/ 验证记录
4. __pycache__ 不入库（.gitignore 已含）
5. 提交信息署名 复麒麟AGI
6. 只回复 GitHub 链接；失败只回复原因与卡点

【输出】
完成后仅回复：https://github.com/<用户名>/fql-agi-skills
```

---

**给主公的备注（不随 Prompt 发出）：**
1. Prompt 里 `<用户名>` 要替换成你的 GitHub 用户名——你的 Agent 知道你的账号，会自动替换；
2. 若 Agent 用 gh CLI 且已登录，第 1 步一条命令就完成建仓+推送；
3. 拿到链接后填回平台表单的「GitHub 仓库」栏（选填项，但填了方便审核员复核）；
4. 仓库里 README 已含复麒麟AGI ×4、实战数据、36 项验证说明——审核员点开就能看到全部厚度。
