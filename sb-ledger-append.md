# sb-ledger-append

applies_to: CONTRACT v1 ｜ review_by: 2027-01-15

**何时用**：任何轮次产生了新的可检验断言（来自文献核验或本轮运行），要写进 `research/ledger/assertions.md` 时。
**何时不用**：只是记录流程、张力、失败——那些写 `rounds/<id>-out.md`，不进台账；台账只收"前提—预测—反例"结构完整的断言。
**输入**：新断言的 id、单句 claim、premise、counter_form、locator（或 none）、status、derived_from（Preliminary 必填）、席位。
**输出**：`ledger/assertions.md` 追加一行（append-only，禁止覆盖旧行）。
**失败怎么办**：locator 写不出 → status 必须是 TBD，不得写 Verified；字段缺失 → 不写入，回轮次补齐后再追加。

## 步骤

1. 打开 `ledger/assertions.md`，确认最后一条的 id 序号，新 id 沿用 `A-<材料代号>-<序号>` 且不复用。
2. claim 必须是单句、可否证、含"在…条件下"；写不出单句就拆成两条。
3. 三态自检：locator=none ⇒ 只能 TBD；二手转述/本仓推断 ⇒ Preliminary + derived_from 推断链；TBD 升格必须新增证据+locator 并在行内记录升格人与日期。
4. asof 填当天日期（YYYY-MM-DD），by 填席位标识。
5. 追加一行（表格行，列序与表头一致），保存。
6. 自检：新增行 9 列全非空（derived_from 对 TBD/Verified 可写 —）；id 与历史不重复。

## 本仓实例

- R03 追加 A-TNS-01/02/03（Preliminary，derived_from 指向张力分析）。
- 运行类断言（如"RE 臂在 36° 格 F=…"）的 locator 写运行编号+种子，不写页码。
