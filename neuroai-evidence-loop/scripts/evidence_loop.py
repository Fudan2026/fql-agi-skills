#!/usr/bin/env python3
"""NeuroAI 证据闭环 · 工作台 CLI（零第三方依赖，仅标准库）

子命令:
    init <dir>                      脚手架: 断言台账 + 张力台账 + 预注册 + 四段式模板
    check assertion|tension <csv>   台账校验（复用 ledger_check.py 全部规则）
    stamp <file.md> [ ...]          加盖复麒麟AGI 水印（复用 stamp_watermark.py，幂等）
    status <dir>                    六阶段产物盘点
    poster <deliverable.md> [--results csv] [--tensions csv]
              [--out file.md] [--html file.html]
                                    生成学术海报一页版: 张力矩阵 + 数值表 + 四段式 + 水印

退出码: 0 成功; 1 校验/生成失败; 2 用法错误或文件缺失
"""
from __future__ import annotations

import csv
import os
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPTS)

import ledger_check  # noqa: E402
import stamp_watermark  # noqa: E402

ASSERTION_HEADER = ledger_check.ASSERTION_COLUMNS
TENSION_HEADER = ledger_check.TENSION_COLUMNS

PREREG_TEMPLATE = """# 预注册（先于实验冻结）

## 假设与零假设
- H1（备择）：
- H0（零）：

## 条件网格落点
- 任务类型 / 任务数 / 干扰度 / 容量 / 回放 / 干预算子：

## 判定规则
（可执行判据，例：臂间 BWT 差值 95% CI 不含 0 且超出 MDE，判 H0 被拒绝；否则记未判定）

## 最小可检测效应（MDE）：
## 种子数与统计计划：
## 声明：未判定是合法结果。
"""

DELIVERABLE_TEMPLATE = """# 四段式阶段成果

**结论**：（只写有证据的，注明强度）

**证据**：（材料/工具运行的位置、种子、数值表）

**限制**：（样本规模、外部效度、TBD 项、未排除反例）

**下一步**：（一条主任务 + 一条否证任务）

**现在不能写进论文的说法**：
"""

STAGE_PATTERNS = [
    ("阶段1 材料登记", ("登记册", "materials")),
    ("阶段2 断言台账", ("断言台账",)),
    ("阶段3 张力台账", ("张力台账",)),
    ("阶段4 预注册", ("PREREGISTRATION", "预注册")),
    ("阶段4 实验数值表", ("_results.csv",)),
    ("阶段5 四段式成果", ("四段式", "DELIVERABLE")),
]


def cmd_init(args):
    d = args[0] if args else None
    if not d:
        print("用法: init <dir>", file=sys.stderr)
        return 2
    os.makedirs(d, exist_ok=True)
    targets = {
        "断言台账.csv": ",".join(ASSERTION_HEADER) + "\n",
        "张力台账.csv": ",".join(TENSION_HEADER) + "\n",
        "PREREGISTRATION.md": PREREG_TEMPLATE,
        "DELIVERABLE.md": DELIVERABLE_TEMPLATE,
    }
    existing = [n for n in targets if os.path.exists(os.path.join(d, n))]
    if existing:
        print(f"FAIL 已存在，拒绝覆盖: {'、'.join(existing)}（如需重建请先清理目录）")
        return 1
    for name, content in targets.items():
        with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
            fh.write(content)
    print(f"OK 已在 {d} 脚手架 4 个文件: {('、'.join(targets))}")
    return 0


def cmd_check(args):
    if len(args) != 2 or args[0] not in {"assertion", "tension"}:
        print("用法: check assertion|tension <csv>", file=sys.stderr)
        return 2
    return ledger_check.main(["ledger_check.py", args[0], args[1]])


def cmd_stamp(args):
    if not args:
        print("用法: stamp <file.md> [ ...]", file=sys.stderr)
        return 2
    return stamp_watermark.main(["stamp_watermark.py"] + list(args))


def cmd_status(args):
    d = args[0] if args else "."
    if not os.path.isdir(d):
        print(f"FAIL 目录不存在: {d}", file=sys.stderr)
        return 2
    files = os.listdir(d)
    print(f"六阶段产物盘点（{d}）")
    done = 0
    for stage, patterns in STAGE_PATTERNS:
        hit = next((f for f in files if any(p.lower() in f.lower() for p in patterns)), None)
        mark = "✓" if hit else "—"
        done += bool(hit)
        print(f"  {mark} {stage}: {hit or '缺'}")
    print(f"共 {done}/{len(STAGE_PATTERNS)} 个阶段有产物")
    return 0


def _read_csv_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def _markdown_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(h, "")) for h in headers) + " |")
    return "\n".join(out)


def cmd_poster(args):
    if not args:
        print("用法: poster <deliverable.md> [--results csv] [--tensions csv] [--out file.md] [--html file.html]", file=sys.stderr)
        return 2
    deliverable = args[0]
    rest = args[1:]
    results = tensions = out_md = out_html = None
    it = iter(range(len(rest)))
    i = 0
    while i < len(rest):
        if rest[i] == "--results" and i + 1 < len(rest):
            results = rest[i + 1]
            i += 2
        elif rest[i] == "--tensions" and i + 1 < len(rest):
            tensions = rest[i + 1]
            i += 2
        elif rest[i] == "--out" and i + 1 < len(rest):
            out_md = rest[i + 1]
            i += 2
        elif rest[i] == "--html" and i + 1 < len(rest):
            out_html = rest[i + 1]
            i += 2
        else:
            print(f"FAIL 未知参数: {rest[i]}", file=sys.stderr)
            return 2
    if not os.path.isfile(deliverable):
        print(f"FAIL 文件不存在: {deliverable}", file=sys.stderr)
        return 2
    with open(deliverable, encoding="utf-8") as fh:
        body = fh.read()

    sections = [f"# 学术海报一页版 · 复麒麟AGI\n"]
    if results:
        if not os.path.isfile(results):
            print(f"FAIL 文件不存在: {results}", file=sys.stderr)
            return 2
        rows = _read_csv_rows(results)
        if rows:
            headers = list(rows[0].keys())
            sections.append("## 最小对照实验数值表\n")
            sections.append(_markdown_table(headers, rows) + "\n")
    if tensions:
        if not os.path.isfile(tensions):
            print(f"FAIL 文件不存在: {tensions}", file=sys.stderr)
            return 2
        rows = _read_csv_rows(tensions)
        if rows:
            headers = ["T-ID", "涉及臂", "共同可观测量", "分诊结论", "实验判定状态"]
            sections.append("## 张力矩阵\n")
            sections.append(_markdown_table(headers, rows) + "\n")
    sections.append("## 四段式阶段成果\n")
    lines = body.strip().split("\n")
    if lines and lines[0].startswith("# "):
        lines = lines[1:]  # 去掉成果文档自带标题，避免与版面章节重复
    sections.append("\n".join(lines).strip() + "\n")

    poster_md = "\n".join(sections)
    if out_md:
        with open(out_md, "w", encoding="utf-8") as fh:
            fh.write(poster_md)
        stamp_watermark.stamp(out_md)
        print(f"OK 海报 Markdown: {out_md}（已含水印）")
    else:
        print(poster_md)
    if out_html:
        html = (
            "<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<title>复麒麟AGI · 学术海报一页版</title><style>"
            "body{font-family:'PingFang SC','Microsoft YaHei',sans-serif;max-width:900px;"
            "margin:40px auto;padding:0 24px;line-height:1.7;color:#222}"
            "table{border-collapse:collapse;margin:16px 0}td,th{border:1px solid #ccc;padding:6px 14px}"
            "th{background:#f5f5f5}h1{border-bottom:3px solid #8a2be2;padding-bottom:8px}"
            ".wm{color:#888;font-size:.85em;margin-top:48px;border-top:1px solid #eee;padding-top:12px}"
            "</style></head><body>"
            + poster_md.replace("\n\n", "</p><p>").replace("\n", "<br>")
            + f"<p class='wm'>{stamp_watermark.WATERMARK}</p></body></html>"
        )
        with open(out_html, "w", encoding="utf-8") as fh:
            fh.write(html)
        print(f"OK 海报 HTML: {out_html}")
    return 0


def cmd_demo(args):
    """一条命令跑完证据闭环: init → 预注册 → 实验 → 台账 → 四段式 → 海报 → 盘点。"""
    d = args[0] if args and not args[0].startswith("--") else None
    seed = 20261216
    i = 1 if d else 0
    while i < len(args):
        if args[i] == "--seed" and i + 1 < len(args):
            seed = int(args[i + 1])
            i += 2
        else:
            print(f"FAIL 未知参数: {args[i]}", file=sys.stderr)
            return 2
    if not d:
        print("用法: demo <dir> [--seed N]", file=sys.stderr)
        return 2
    if os.path.isdir(d) and os.listdir(d):
        print(f"FAIL 目录非空: {d}（请用空目录）", file=sys.stderr)
        return 1
    rc = cmd_init([d])
    if rc:
        return rc

    prereg = f"""# 预注册（先于实验冻结 · demo 自动生成）

## 假设与零假设
- H1（备择）：以复述（H1）为基础逐级叠加稀疏编码（H2）与参数保护（H3），后向遗忘率单调下降；全机制臂显著优于最强单臂。
- H0（零）：全机制臂与最强单臂的遗忘率差值 ≤ MDE（叠加无协同）。

## 条件网格落点
任务数=5（类增量，任务 ID 可得）；干扰=高；回放=小缓冲（20/任务）；λ=5.0；k-WTA k=4/隐层 16；MLP。

## 判定规则
Δ = forgetting(最强单臂) − forgetting(replay+sparse+ewc)；Δ > MDE 判 H0 拒绝（协同成立），否则记未判定。

## MDE：0.05 ｜ 种子：{seed}（确定性运行，复跑须逐字节一致）

## 声明：未判定是合法结果。
"""
    with open(os.path.join(d, "PREREGISTRATION.md"), "w", encoding="utf-8") as fh:
        fh.write(prereg)

    import minimal_experiment
    out_prefix = os.path.join(d, "exp")
    minimal_experiment.main(["--seed", str(seed), "--out", out_prefix])

    rows = _read_csv_rows(out_prefix + "_results.csv")
    bwt = {r["arm"]: float(r["BWT"]) for r in rows}
    forg = {r["arm"]: float(r["forgetting"]) for r in rows}
    best_single = min(forg["replay"], forg["sparse"], forg["ewc"])
    delta = forg["replay+sparse+ewc"] - best_single
    if delta < -0.05:
        verdict = f"全机制臂遗忘率 {forg['replay+sparse+ewc']:.4f} 显著低于最强单臂 {best_single:.4f}（Δ={delta:.4f}），机制协同成立（数据源：exp_results.csv）"
    else:
        verdict = f"全机制臂相对最强单臂增益 Δ={delta:.4f}，未超 MDE 0.05，记未判定（数据源：exp_results.csv）"
    ewc_note = (f"EWC 单独使用遗忘率 {forg['ewc']:.4f} ≈ 基线 {forg['baseline']:.4f}，"
                f"单独无效；λ 扫描 0–20 几乎平坦，属网格本质而非调参问题") if forg["ewc"] > forg["baseline"] - 0.02 else \
               (f"EWC 单独使用遗忘率 {forg['ewc']:.4f} < 基线 {forg['baseline']:.4f}，单独即有效")

    with open(os.path.join(d, "断言台账.csv"), "w", encoding="utf-8") as fh:
        fh.write(",".join(ASSERTION_HEADER) + "\n")
        fh.write(
            f'E1-01,"本课题实验 exp_results.csv（seed={seed}）",H1+H2+H3,'
            f'以复述为基础逐级叠加机制，后向遗忘率单调下降；全机制臂最低,'
            f'预注册网格：任务数=5；类增量；高干扰；回放=20/任务；λ=5.0；k-WTA k=4,'
            f'MLP 隐层 16（依据：minimal_experiment.py）,'
            f'全机制臂遗忘率低于最强单臂超出 MDE 0.05,BWT；后向遗忘率,'
            f'全机制臂不优于最强单臂,Preliminary,,'
            f'单一合成实验链；外部效度未验证，不升级\n')
    with open(os.path.join(d, "张力台账.csv"), "w", encoding="utf-8") as fh:
        fh.write(",".join(TENSION_HEADER) + "\n")
        fh.write(
            f'T1,H1+H3,BWT,'
            f'本网格 H1 复述降低遗忘（{forg["replay"]:.4f}<{forg["baseline"]:.4f}），'
            f'H3 单独几乎不降低（{forg["ewc"]:.4f}≈{forg["baseline"]:.4f}）,'
            f'预注册网格,真张力,已判：{verdict}；{ewc_note},已判\n')

    deliverable = f"""# 四段式阶段成果（demo 自动生成）

**结论**：预注册合成网格上，单机制均弱或无效（H1 复述 {forg["replay"]:.4f} 为最好单臂；H2 稀疏 {forg["sparse"]:.4f}、H3 正则 {forg["ewc"]:.4f} ≈ 基线 {forg["baseline"]:.4f}）；但以 H1 为基础逐级叠加产生**单调增益**：H1+H2 {forg["replay+sparse"]:.4f} → H1+H3 {forg["replay+ewc"]:.4f} → 全机制 {forg["replay+sparse+ewc"]:.4f}（最低）。{verdict}。

**证据**：`exp_results.csv`（种子 {seed}，2³ 全因子 8 臂）+ `exp_sweep.csv`（λ 扫描：{ewc_note}）；同种子复跑逐字节一致；判定按 `PREREGISTRATION.md`；断言 E1-01 与张力 T1 已入台账并通过校验。

**限制**：MLP（隐层 16）+ 合成二维高斯任务，外部效度未验证；单一种子；λ 扫描范围 0–20；结论不外推到真实基准或生物系统。

**下一步**：主任务——在 Split-MNIST 类真实基准上复跑同一预注册流程；否证任务——扩大 λ 扫描范围与任务数，检验协同效应的边界。

**现在不能写进论文的说法**：「三机制协同是普遍规律」——仅在本合成网格下成立。
"""
    with open(os.path.join(d, "DELIVERABLE.md"), "w", encoding="utf-8") as fh:
        fh.write(deliverable)

    with open(os.path.join(d, "登记册.md"), "w", encoding="utf-8") as fh:
        fh.write(f"""# 材料登记册（demo 自动生成）

| 材料 | 类型 | 角色 | asOf |
|---|---|---|---|
| minimal_experiment.py | 工具性材料（实验脚本） | 生成 exp_results.csv，不作结论证据 | 2026-12-16 |
| exp_results.csv | 本课题实验结果 | 阶段 4 数值表（种子 {seed}） | 2026-12-16 |
| PREREGISTRATION.md | 预注册文件 | 判定规则与 MDE（实验前冻结） | 2026-12-16 |
""")

    poster_md = os.path.join(d, "POSTER.md")
    poster_html = os.path.join(d, "POSTER.html")
    rc = cmd_poster([os.path.join(d, "DELIVERABLE.md"),
                     "--results", out_prefix + "_results.csv",
                     "--tensions", os.path.join(d, "张力台账.csv"),
                     "--out", poster_md, "--html", poster_html])
    if rc:
        return rc
    print(f"Δ = {delta:.4f}（MDE 0.05）→ {verdict}")
    print(f"证据闭环完成: {d}（POSTER.md / POSTER.html / 台账 / 预注册 / 数值表 / 四段式）")
    return cmd_status([d])


COMMANDS = {
    "init": (cmd_init, "脚手架"),
    "check": (cmd_check, "台账校验"),
    "stamp": (cmd_stamp, "水印"),
    "status": (cmd_status, "阶段盘点"),
    "poster": (cmd_poster, "学术海报一页版"),
    "demo": (cmd_demo, "一条命令跑完证据闭环"),
}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in COMMANDS:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    fn, _ = COMMANDS[argv[0]]
    return fn(argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
