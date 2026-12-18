# 验证日志（skill-creator 三类验证要求）

Skill：neuroai-evidence-loop
日期：2026-12-16
验证环境：macOS，python3（仅标准库，无第三方依赖）

## 1. 成功用例（exit 0）

```
$ python3 scripts/ledger_check.py assertion validation/valid_assertion_demo.csv
PASS [assertion] validation/valid_assertion_demo.csv: 3 条记录全部通过
$ python3 scripts/ledger_check.py tension validation/valid_tension_demo.csv
PASS [tension] validation/valid_tension_demo.csv: 3 条记录全部通过
```

## 2. 非法输入（exit 1，逐行报错）

```
$ python3 scripts/ledger_check.py assertion validation/invalid_assertion_demo.csv
FAIL [assertion] validation/invalid_assertion_demo.csv
  - 第 2 行（A-ID=demo-1）: 必填字段「来源」为空
  - 第 2 行（A-ID=demo-1）: A-ID 格式应为 A<锚点号>-<序号>（如 A1-03 / T1）
  - 第 2 行（A-ID=demo-1）: 证据等级「confirmed」不在 Verified/Preliminary/TBD 中（TBD 不得写作其他词）
  - 第 2 行（A-ID=demo-1）: 机制臂「H9」应为 H1/H2/H3/跨臂或其组合
  - 第 3 行（A-ID=D1-01）: Verified 必须给出独立证据链（证据来源为空）
```

## 3. 缺失依赖 / 错误用法（exit 2）

```
$ python3 scripts/ledger_check.py assertion validation/does_not_exist.csv
FAIL [assertion] 文件不存在: validation/does_not_exist.csv        # stderr，exit=2
$ python3 scripts/ledger_check.py                                  # 无参数
（打印用法，exit=2）
```

## 修复记录

- 首轮验证发现：文件缺失时误返回 exit=1，与文档「2 = 用法/文件缺失」不符；已在 main() 增加前置 `os.path.isfile` 检查并复测，返回 2，通过。

## 结论

校验器行为与 `SKILL.md` 文档一致：0 = 通过；1 = 校验失败（按行号修复）；2 = 用法错误或文件缺失。演示台账中的记录均为合成示例（来源列已注明「非真实文献」），不是课题正式证据。

## 4. 平台导入与对话内实际调用（2026-12-16 补录）

- 导入：用户经客户端「设置 → Skills → Local Skills」完成；Skill 副本落盘于 inkstone-plugin-skills/local/ 与 native-files/local-neuroai-evidence-loop，并在后续会话技能目录中以 `local-neuroai-evidence-loop` 被发现。
- 调用：通过技能目录正式加载 `local-neuroai-evidence-loop`，按其「工具与产物」节执行：
  - `ledger_check.py assertion demo/断言台账_演示.csv` → PASS（3 条记录），exit 0
  - `ledger_check.py tension validation/valid_tension_demo.csv` → PASS（3 条记录），exit 0
- 二次调用（阶段 3 张力抽取与分诊）：产出 `demo/张力台账_演示.csv`（3 组张力，含 1 组伪张力分诊），`ledger_check.py tension demo/张力台账_演示.csv` → PASS（3 条记录），exit 0
- 结论：导入有效、调用有效，Skill 已满足「创建—上传—对话中实际调用验证」三项要求。

## 5. v1.1 本地优化：复麒麟AGI 品牌与水印（2026-12-16）

变更：SKILL.md 增加复麒麟AGI 归属标识与硬纪律 8（产物强制水印）；four-part-deliverable.md 模板增加水印强制项与反面清单项；新增 `scripts/stamp_watermark.py`（零依赖、幂等）。台账 CSV 表头结构不变，由 ledger_check.py 继续保护。

水印工具验证（与 ledger_check 退出码约定一致）：
```
$ python3 scripts/stamp_watermark.py demo/四段式成果_演示.md
STAMP 已加盖复麒麟AGI 水印: demo/四段式成果_演示.md        # exit=0
$ python3 scripts/stamp_watermark.py demo/四段式成果_演示.md
SKIP 已含水印，幂等跳过: demo/四段式成果_演示.md            # exit=0，未重复加盖
$ python3 scripts/stamp_watermark.py demo/不存在.md         # exit=2
$ python3 scripts/stamp_watermark.py                        # exit=2
```
回归：ledger_check.py 对断言/张力演示台账仍 PASS（exit 0）。水印落地检查：`demo/四段式成果_演示.md` 文末含「—— 复麒麟AGI · NeuroAI 证据闭环 · 本产物由复麒麟AGI 科研技能生成 ——」。

说明：平台已导入的是冻结哈希版本（revisions/6ff0cee7…），本地主本 v1.1 的变更不影响其运行；如需平台侧同步 v1.1，重新走一次 Local Skills 导入即可。

## 6. v2.0 验证（2026-12-16）

### 6.1 最小对照实验（minimal_experiment.py）

```
$ python3 scripts/minimal_experiment.py --out run_a      # 首跑
$ python3 scripts/minimal_experiment.py --out run_b      # 同种子复跑
$ diff run_a_results.csv run_b_results.csv && diff run_a_summary.md run_b_summary.md
REPRODUCED: 两次输出完全一致                              # 硬纪律 6 自带验证
```
数值（seed=20261216, tasks=5）：baseline 遗忘 0.6275；replay 0.4775；ewc 0.6287（该网格下单独 EWC 不起作用——真张力实例）；replay+ewc 0.0738（组合最优）。
修复记录：首版 zip(*acc_history) 被最短行截断导致 BWT 恒为 0，已改为逐任务峰值计算后复测通过。

### 6.2 工作台 CLI（evidence_loop.py）

```
$ evidence_loop.py init validation/v2/scaffold          # OK，4 个文件
$ evidence_loop.py init validation/v2/scaffold          # FAIL 拒绝覆盖，exit=1
$ evidence_loop.py status ../../demo                    # 3/6 阶段有产物，exit=0
$ evidence_loop.py check assertion valid_assertion_demo.csv   # PASS，exit=0
$ evidence_loop.py poster 四段式成果_演示.md --results ... --tensions ... --out poster.md --html poster.html
                                                        # OK，exit=0；错误参数路径 FAIL 文件不存在
```
产物：`validation/v2/poster.md`（海报一页版：数值表 + 张力矩阵 + 四段式 + 水印）与 `poster.html`（同内容 HTML 版，可直接打印为学术海报）。

### 6.3 回归

ledger_check.py 对断言/张力演示台账仍 PASS（exit 0）。

## 7. V2 验收运行（2026-12-16，demo/v2_experiment/）

完整六阶段端到端执行，全部产物落在 `demo/v2_experiment/`：

1. `evidence_loop.py init demo/v2_experiment` → 脚手架 4 文件；
2. 预注册先于实验冻结（`PREREGISTRATION.md`：H0/H1、判定规则 Δ>MDE 0.05、种子 20261216）；
3. `minimal_experiment.py` 正式运行 + 同种子复跑 → `diff` 逐字节一致（REPRODUCED）；
4. 判定：Δ = −0.0738 − (−0.4775) = 0.4037 > 0.05 → H0 被拒绝；EWC 单独无效（0.6287≈基线 0.6275）为真张力发现；
5. 断言 E1-01 与张力 T1 入台账 → `check` PASS（修复：A-EXP-01/T-EXP-01 不符合 ID 格式，分别改为 E1-01/T1）；
6. 四段式成果 `DELIVERABLE.md`（含水印）；
7. `poster` 生成 `POSTER.md` + `POSTER.html`（数值表 + 张力矩阵 + 四段式 + 水印为末行）；
8. `status` → **6/6 阶段有产物**。

修复记录：水印幂等检查由「含品牌词即跳过」改为「含完整水印行才跳过」——原实现会被标题中的品牌词误判跳过文末水印，已修复并复测。

## 8. demo 子命令与 README（2026-12-16 补强）

- `evidence_loop.py demo <空目录>` 一条命令跑完证据闭环：init → 预注册 → 四臂实验 → 台账 → 四段式 → 海报 → 盘点。实测 `demo demo/v2_demo_run`：Δ=0.4037 > MDE，H0 被拒绝，**6/6 阶段有产物**，exit=0；非空目录防护生效（exit=1）。
- 新增包内 `README.md`（评委第一屏：30 秒上手、命令表、适用边界、证据指针）。
- demo 运行产物：`demo/v2_demo_run/`（PREREGISTRATION.md、exp_results.csv、断言台账.csv、张力台账.csv、DELIVERABLE.md、POSTER.md、POSTER.html、登记册.md）。

## 9. v2.1 验收运行（2026-12-18，demo/v21_run/）

升级内容：`minimal_experiment.py` 升级为机制全因子（2³=8 臂，含 H2 稀疏 k-WTA），模型升级为 MLP（隐层 16），新增 `--lambda-sweep`；`demo` 文案全数据驱动。

```
$ evidence_loop.py demo demo/v21_run
Δ = -0.1488（MDE 0.05）→ 全机制臂遗忘率 0.2512 显著低于最强单臂 0.4000（Δ=-0.1488），机制协同成立
六阶段盘点: 6/6 阶段有产物                                       # exit=0
```

关键数值（seed=20261216，8 臂全因子）：
| 臂 | 后向遗忘率 |
|---|---|
| baseline | 0.6012 |
| replay (H1) | 0.4000 |
| sparse (H2) | 0.6050 |
| ewc (H3) | 0.5912 |
| replay+sparse | 0.3450 |
| replay+ewc | 0.2600 |
| sparse+ewc | 0.5912 |
| replay+sparse+ewc | **0.2512** |

发现：单机制均弱/无效；以 H1 为基础逐级叠加产生**单调增益**（0.60→0.40→0.345→0.26→0.2512）——机制协同的直接证据。λ 扫描（0/1/5/20）几乎平坦（0.5925→0.5912），EWC 单独无效属网格本质而非调参问题。同种子复跑逐字节一致（REPRODUCED）。

修复记录：`rm -rf` 清理旧目录触发文件审批被拒（FILE_APPROVAL_DECLINED），改用全新空目录直接运行 demo，无阻塞。
