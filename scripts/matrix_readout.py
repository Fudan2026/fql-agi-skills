#!/usr/bin/env python3
"""因子网格读数器（零第三方依赖）：逐种子 CSV → 二维均值矩阵 + 可选两格差值

用法:
    python3 matrix_readout.py <grid.csv> --factors "col1,col2" [--metric F] [--delta "a/b-c/d"]

规则:
    - 因子列 + seed 列（名字含 seed）以外的数值列为候选指标
    - 格 = (因子1 值, 因子2 值) 的指标均值；缺格标「缺」；格内标 n
    - --delta "f1v1/f2v1-f1v2/f2v2" 输出两格均值差

退出码: 0 成功; 1 因子/指标列不存在; 2 用法/文件缺失
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys


def is_number(s):
    try:
        float(s)
        return True
    except (TypeError, ValueError):
        return False


def main(argv=None):
    ap = argparse.ArgumentParser(description="因子网格读数：逐种子 CSV → 均值矩阵")
    ap.add_argument("csv", help="逐种子 CSV")
    ap.add_argument("--factors", required=True, help="两个因子列，逗号分隔（如 br,le）")
    ap.add_argument("--metric", default=None, help="指标列（默认第一个非 seed 数值列）")
    ap.add_argument("--delta", default=None, help="两格差值，格式 f1v1/f2v1-f1v2/f2v2")
    args = ap.parse_args(argv)

    f1c, f2c = [c.strip() for c in args.factors.split(",")]
    try:
        with open(args.csv, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            columns = reader.fieldnames or []
            rows = list(reader)
    except FileNotFoundError:
        print(f"FAIL 文件不存在: {args.csv}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f"FAIL 非合法 UTF-8: {args.csv}", file=sys.stderr)
        return 2

    for c in (f1c, f2c):
        if c not in columns:
            print(f"FAIL 因子列不存在: {c}（可用: {columns}）", file=sys.stderr)
            return 1

    metric = args.metric
    if metric is None:
        for c in columns:
            if "seed" not in c.lower() and c not in (f1c, f2c) and rows and is_number(rows[0][c]):
                metric = c
                break
    if metric is None or metric not in columns:
        print(f"FAIL 指标列不存在: {metric or '（未指定且未找到数值列）'}", file=sys.stderr)
        return 1

    cells = {}
    for r in rows:
        key = (r[f1c].strip(), r[f2c].strip())
        cells.setdefault(key, []).append(float(r[metric]))

    def sort_vals(vals):
        try:
            return sorted(vals, key=float)
        except ValueError:
            return sorted(vals)
    f1_vals = sort_vals({k[0] for k in cells})
    f2_vals = sort_vals({k[1] for k in cells})

    def cell_mean(a, b):
        v = cells.get((a, b))
        return statistics.mean(v) if v else None

    print(f"网格读数: {args.csv} ｜ 指标={metric}（均值，格内 n）")
    header = [f"{f1c}\\{f2c}"] + f2_vals + ["n分布"]
    print("| " + " | ".join(header) + " |")
    print("|" + "---|" * len(header))
    for a in f1_vals:
        row = [a]
        ns = []
        for b in f2_vals:
            v = cells.get((a, b))
            if v is None:
                row.append("缺")
            else:
                row.append(f"{statistics.mean(v):.4f}")
                ns.append(str(len(v)))
        row.append("/".join(ns))
        print("| " + " | ".join(row) + " |")

    if args.delta:
        try:
            (a1, b1), (a2, b2) = [tuple(s.split("/")) for s in args.delta.split("-", 1)]
            m1, m2 = cell_mean(a1, b1), cell_mean(a2, b2)
            if m1 is None or m2 is None:
                print(f"FAIL delta 引用的格不存在: ({a1},{b1}) 或 ({a2},{b2})", file=sys.stderr)
                return 1
            print(f"\n差值: ({a1}/{b1}) − ({a2}/{b2}) = {m1:.4f} − {m2:.4f} = {m1 - m2:+.4f}")
        except ValueError:
            print(f"FAIL delta 格式应为 f1v1/f2v1-f1v2/f2v2: {args.delta}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
