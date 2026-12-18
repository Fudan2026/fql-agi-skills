#!/usr/bin/env python3
"""实验结果统计聚合：同 schema 的多个运行结果 CSV → 每臂 mean/std/min/max/n。

用法:
    python3 stats_digest.py <run1.csv> [run2.csv ...] [--out digest.csv]

规则:
    - 所有输入 CSV 表头必须一致；非数值列作为分组键（如 arm），要求取值集合一致
    - 数值列按组计算 mean / std / min / max / n（stdlib statistics，无第三方依赖）
    - 摘要同时打印 Markdown 表并写出 --out CSV

退出码: 0 成功; 1 输入不合规; 2 用法/文件缺失
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def is_number(s):
    try:
        float(s)
        return True
    except (TypeError, ValueError):
        return False


def main(argv=None):
    ap = argparse.ArgumentParser(description="多运行结果 CSV → 每组统计摘要")
    ap.add_argument("inputs", nargs="+", help="两个及以上同 schema 的结果 CSV")
    ap.add_argument("--out", default=None, help="摘要输出 CSV 路径")
    args = ap.parse_args(argv)

    all_rows = []
    header = None
    for p in args.inputs:
        try:
            rows = read_rows(p)
        except FileNotFoundError:
            print(f"FAIL 文件不存在: {p}", file=sys.stderr)
            return 2
        if not rows:
            print(f"FAIL 空文件: {p}", file=sys.stderr)
            return 1
        if header is None:
            header = list(rows[0].keys())
        elif list(rows[0].keys()) != header:
            print(f"FAIL 表头不一致: {p}", file=sys.stderr)
            return 1
        all_rows.extend(rows)

    if len(args.inputs) < 2:
        print("FAIL 至少需要 2 个输入文件才有聚合意义", file=sys.stderr)
        return 2

    numeric_cols, key_cols = [], []
    for c in header:
        (numeric_cols if all(is_number(r[c]) for r in all_rows) else key_cols).append(c)
    if not numeric_cols:
        print("FAIL 未发现数值列", file=sys.stderr)
        return 1

    groups = {}
    for r in all_rows:
        key = tuple(r[c] for c in key_cols)
        groups.setdefault(key, []).append(r)

    digest_rows = []
    for key in sorted(groups):
        grp = groups[key]
        row = {c: v for c, v in zip(key_cols, key)}
        row["n"] = len(grp)
        for c in numeric_cols:
            vals = [float(r[c]) for r in grp]
            row[f"{c}_mean"] = f"{statistics.mean(vals):.4f}"
            row[f"{c}_std"] = f"{statistics.stdev(vals):.4f}" if len(vals) > 1 else "0.0000"
            row[f"{c}_min"] = f"{min(vals):.4f}"
            row[f"{c}_max"] = f"{max(vals):.4f}"
        digest_rows.append(row)

    out_cols = key_cols + ["n"] + [f"{c}_{s}" for c in numeric_cols for s in ("mean", "std", "min", "max")]
    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=out_cols)
            w.writeheader()
            w.writerows(digest_rows)
        print(f"OK 摘要已写出: {args.out}（{len(args.inputs)} 个输入 → {len(digest_rows)} 组）")
    print("| " + " | ".join(out_cols) + " |")
    print("|" + "---|" * len(out_cols))
    for r in digest_rows:
        print("| " + " | ".join(str(r[c]) for c in out_cols) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
