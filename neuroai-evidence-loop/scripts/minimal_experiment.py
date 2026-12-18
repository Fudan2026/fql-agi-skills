#!/usr/bin/env python3
"""NeuroAI 证据闭环 · 最小对照实验 v2.1（机制全因子组合，零第三方依赖，确定性）

机制臂（2^3 全因子）:
    baseline            无机制
    replay              H1 交错复述（小缓冲回放）
    sparse              H2 稀疏编码（隐层 k-WTA，k=4/16）
    ewc                 H3 参数重要性保护（对角 Fisher）
    replay+sparse       H1+H2
    replay+ewc          H1+H3
    sparse+ewc          H2+H3
    replay+sparse+ewc   H1+H2+H3（全机制）

模型: 2 → 16（ReLU；稀疏臂 k-WTA）→ 1（sigmoid）
任务: 二维二分类高斯任务序列（类增量，任务 ID 可得）
指标: 逐任务 ACC、总体 ACC、BWT（后向迁移）、后向遗忘率

参数:
    --tasks 5  --steps 1000  --seed 20261216  --buffer 20  --lambda 5.0  --lr 0.03
    --hidden 16  --kwta 4
    --lambda-sweep "0,1,5,20"  额外输出 ewc 臂的 λ 扫描表

输出: <prefix>_results.csv / <prefix>_sweep.csv（可选）/ <prefix>_summary.md（含水印）
退出码: 0 成功；2 用法错误
"""
from __future__ import annotations

import argparse
import csv
import math
import random

ARMS = [
    "baseline", "replay", "sparse", "ewc",
    "replay+sparse", "replay+ewc", "sparse+ewc", "replay+sparse+ewc",
]


def make_tasks(num_tasks: int):
    tasks = []
    for t in range(num_tasks):
        angle = 2 * math.pi * t / num_tasks
        tasks.append(((math.cos(angle), math.sin(angle)),
                      (-math.cos(angle), -math.sin(angle))))
    return tasks


def sample_batch(task, rng, n, sigma=0.35):
    (mx, my), (nx, ny) = task
    xs, ys = [], []
    for _ in range(n):
        if rng.random() < 0.5:
            xs.append((rng.gauss(mx, sigma), rng.gauss(my, sigma)))
            ys.append(1)
        else:
            xs.append((rng.gauss(nx, sigma), rng.gauss(ny, sigma)))
            ys.append(0)
    return xs, ys


class MLP:
    """2→H(ReLU/k-WTA)→1，纯 stdlib，参数与对角 Fisher 全量管理。"""

    def __init__(self, hidden: int, kwta: int, rng: random.Random):
        self.h = hidden
        self.k = min(kwta, hidden)
        self.w1 = [[rng.gauss(0, 0.5) for _ in range(hidden)] for _ in range(2)]
        self.b1 = [0.0] * hidden
        self.w2 = [rng.gauss(0, 0.5) for _ in range(hidden)]
        self.b2 = 0.0

    def forward(self, x):
        hpre = [self.w1[i][j] * x[i] + self.b1[j] for j in range(self.h) for i in (0,)]
        hpre = [self.w1[0][j] * x[0] + self.w1[1][j] * x[1] + self.b1[j] for j in range(self.h)]
        h = [max(0.0, v) for v in hpre]
        mask = [1] * self.h
        if self.k < self.h:
            order = sorted(range(self.h), key=lambda j: -h[j])
            for j in order[self.k:]:
                h[j] = 0.0
                mask[j] = 0
        z = sum(self.w2[j] * h[j] for j in range(self.h)) + self.b2
        return hpre, h, mask, z

    def params(self):
        out = [("b2", self.b2)]
        out += [(f"w2[{j}]", self.w2[j]) for j in range(self.h)]
        out += [(f"b1[{j}]", self.b1[j]) for j in range(self.h)]
        out += [(f"w1[{i}][{j}]", self.w1[i][j]) for i in (0, 1) for j in range(self.h)]
        return out

    def set_params(self, flat):
        self.b2 = flat["b2"]
        for j in range(self.h):
            self.w2[j] = flat[f"w2[{j}]"]
            self.b1[j] = flat[f"b1[{j}]"]
        for i in (0, 1):
            for j in range(self.h):
                self.w1[i][j] = flat[f"w1[{i}][{j}]"]


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def train_step(model, x, y, lr, fisher=None, anchor=None, lam=0.0):
    hpre, h, mask, z = model.forward(x)
    p = sigmoid(z)
    g = p - (1 if y == 1 else 0)
    # 输出层
    model.b2 -= lr * g
    for j in range(model.h):
        gw2 = g * h[j]
        if fisher is not None:
            gw2 += lam * fisher[f"w2[{j}]"] * (model.w2[j] - anchor[f"w2[{j}]"])
        model.w2[j] -= lr * gw2
    # 隐层（k-WTA 零化单元梯度为 0）
    for j in range(model.h):
        if mask[j] == 0:
            continue
        dh = g * model.w2[j] * (1.0 if hpre[j] > 0 else 0.0)
        gb1 = dh
        if fisher is not None:
            gb1 += lam * fisher[f"b1[{j}]"] * (model.b1[j] - anchor[f"b1[{j}]"])
        model.b1[j] -= lr * gb1
        for i in (0, 1):
            gw1 = dh * x[i]
            if fisher is not None:
                gw1 += lam * fisher[f"w1[{i}][{j}]"] * (model.w1[i][j] - anchor[f"w1[{i}][{j}]"])
            model.w1[i][j] -= lr * gw1


def fisher_diag(model, task, rng, n=100):
    f = {k: 0.0 for k, _ in model.params()}
    xs, ys = sample_batch(task, rng, n)
    for x, y in zip(xs, ys):
        hpre, h, mask, z = model.forward(x)
        p = sigmoid(z)
        g = p - (1 if y == 1 else 0)
        f["b2"] += g * g
        for j in range(model.h):
            f[f"w2[{j}]"] += (g * h[j]) ** 2
            if mask[j]:
                dh = g * model.w2[j] * (1.0 if hpre[j] > 0 else 0.0)
                f[f"b1[{j}]"] += dh * dh
                for i in (0, 1):
                    f[f"w1[{i}][{j}]"] += (dh * x[i]) ** 2
    k = len(xs)
    return {kk: v / k for kk, v in f.items()}


def snapshot(model):
    return {k: v for k, v in model.params()}


def acc_on(model, task, rng, n=200):
    xs, ys = sample_batch(task, rng, n)
    c = 0
    for x, y in zip(xs, ys):
        _, _, _, z = model.forward(x)
        if (z > 0) == (y == 1):
            c += 1
    return c / n


def train_arm(arm, tasks, cfg, rng):
    model = MLP(cfg["hidden"], cfg["kwta"] if "sparse" in arm else cfg["hidden"], rng)
    buffer = []
    acc_history = []
    fisher, anchor = None, None
    use_ewc = "ewc" in arm
    use_replay = "replay" in arm

    for t, task in enumerate(tasks):
        for _ in range(cfg["steps"]):
            xs, ys = sample_batch(task, rng, 8)
            if use_replay and buffer:
                rb = rng.sample(buffer, min(cfg["buffer"], len(buffer)))
                xs = xs + [p[0] for p in rb]
                ys = ys + [p[1] for p in rb]
            for x, y in zip(xs, ys):
                train_step(model, x, y, cfg["lr"], fisher, anchor, cfg["lam"])
            if use_replay and len(buffer) < cfg["buffer"] * len(tasks):
                buffer.extend(zip(*sample_batch(task, rng, 2)))
        acc_history.append([acc_on(model, tasks[i], rng) for i in range(t + 1)])
        if use_ewc:
            fisher = fisher_diag(model, task, rng)
            anchor = snapshot(model)

    final = acc_history[-1]
    num = len(acc_history)
    bwt_vals, forg_vals = [], []
    for i in range(num - 1):
        peak_i = max(acc_history[t][i] for t in range(i, num))
        bwt_vals.append(final[i] - peak_i)
        forg_vals.append(max(0.0, peak_i - final[i]))
    return {
        "arm": arm,
        "ACC": sum(final) / len(final),
        "BWT": sum(bwt_vals) / len(bwt_vals) if bwt_vals else 0.0,
        "forgetting": sum(forg_vals) / len(forg_vals) if forg_vals else 0.0,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="机制全因子最小对照实验（确定性，零依赖）")
    ap.add_argument("--tasks", type=int, default=5)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=20261216)
    ap.add_argument("--buffer", type=int, default=20)
    ap.add_argument("--lambda", dest="lam", type=float, default=5.0)
    ap.add_argument("--lr", type=float, default=0.03)
    ap.add_argument("--hidden", type=int, default=16)
    ap.add_argument("--kwta", type=int, default=4)
    ap.add_argument("--lambda-sweep", dest="sweep", default=None,
                    help="如 '0,1,5,20'：额外输出 ewc 臂 λ 扫描表")
    ap.add_argument("--out", default="experiment")
    args = ap.parse_args(argv)
    cfg = {"steps": args.steps, "buffer": args.buffer, "lam": args.lam,
           "lr": args.lr, "hidden": args.hidden, "kwta": args.kwta}

    rows = []
    for arm in ARMS:
        rng = random.Random(args.seed)
        tasks = make_tasks(args.tasks)
        rows.append(train_arm(arm, tasks, cfg, rng))

    csv_path = f"{args.out}_results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["arm", "ACC", "BWT", "forgetting"])
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in r.items()})

    sweep_rows = []
    if args.sweep:
        for lam_str in [s for s in args.sweep.split(",") if s != ""]:
            lam = float(lam_str)
            c = dict(cfg)
            c["lam"] = lam
            rng = random.Random(args.seed)
            tasks = make_tasks(args.tasks)
            r = train_arm("ewc", tasks, c, rng)
            sweep_rows.append({"lambda": lam_str, **{k: round(v, 4) for k, v in r.items() if k != "arm"}})
        with open(f"{args.out}_sweep.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["lambda", "ACC", "BWT", "forgetting"])
            w.writeheader()
            w.writerows(sweep_rows)

    with open(f"{args.out}_summary.md", "w", encoding="utf-8") as fh:
        fh.write("# 最小对照实验 · 数值表（机制全因子）\n\n")
        fh.write(f"- 随机种子: {args.seed}（同种子两次运行逐字节一致）\n")
        fh.write(f"- 参数快照: tasks={args.tasks}, steps={args.steps}, buffer={args.buffer}, "
                 f"lambda={args.lam}, lr={args.lr}, hidden={args.hidden}, kwta={args.kwta}\n")
        fh.write("- 判定规则: 见 PREREGISTRATION.md；本表只报告数值\n\n")
        fh.write("| 臂 | ACC | BWT | 后向遗忘率 |\n|---|---|---|---|\n")
        for r in rows:
            fh.write(f"| {r['arm']} | {r['ACC']:.4f} | {r['BWT']:.4f} | {r['forgetting']:.4f} |\n")
        if sweep_rows:
            fh.write("\n## λ 扫描（ewc 臂）\n\n")
            fh.write("| λ | ACC | BWT | 后向遗忘率 |\n|---|---|---|---|\n")
            for r in sweep_rows:
                fh.write(f"| {r['lambda']} | {r['ACC']:.4f} | {r['BWT']:.4f} | {r['forgetting']:.4f} |\n")
        fh.write("\n—— 复麒麟AGI · NeuroAI 证据闭环 · 本产物由复麒麟AGI 科研技能生成 ——\n")

    print(f"OK 写出 {csv_path}" + (" 与 λ 扫描表" if sweep_rows else ""))
    for r in rows:
        print(f"  {r['arm']:>20}  ACC={r['ACC']:.4f}  BWT={r['BWT']:.4f}  forgetting={r['forgetting']:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
