#!/usr/bin/env python3
"""污染分离与干净子集复算（零第三方依赖）

用法:
    python3 taint_split.py --results <results.csv> --scan <scan.csv> \
        --keys "br,le,seed" [--scan-flag final_finite] [--out clean_stats.csv]

规则:
    - 扫描 CSV 的污染列值为 False/0/否 → 该键污染
    - 结果行按 keys 匹配污染集；未匹配到扫描的键 → 视为干净并计入 unmatched 提示
    - 干净子集按剩余分组列（如 arm）统计 mean/std/n
    - 污染行单独列出（标 tainted，不删除原始数据）

退出码: 0 成功; 1 存在未匹配键; 2 用法/文件缺失
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys

TAINT_FALSE = {"false", "0", "否", "no"}


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def main(argv=None):
    ap = argparse.ArgumentParser(description="污染分离与干净子集复算")
    ap.add_argument("--results", required=True, help="结果 CSV（含分组列与指标列）")
    ap.add_argument("--scan", required=True, help="健全性扫描 CSV")
    ap.add_argument("--keys", required=True, help="两组件共享的键列，逗号分隔")
    ap.add_argument("--scan-flag", default="final_finite", help="扫描中的污染标记列")
    ap.add_argument("--out", default=None, help="干净子集统计输出 CSV")
    args = ap.parse_args(argv)

    keys = [k.strip() for k in args.keys.split(",")]
    try:
        results = read_rows(args.results)
        scan = read_rows(args.scan)
    except FileNotFoundError as e:
        print(f"FAIL 文件不存在: {e}", file=sys.stderr)
        return 2
    if not results or not scan:
        print("FAIL 输入文件为空", file=sys.stderr)
        return 2

    taint = set()
    for r in scan:
        flag = (r.get(args.scan_flag) or "").strip().lower()
        if flag in TAINT_FALSE:
            taint.add(tuple((r[k] or "").strip() for k in keys))

    unmatched = 0
    clean, tainted = [], []
    for r in results:
        key = tuple((r[k] or "").strip() for k in keys)
        if key in taint:
            tainted.append(r)
        else:
            clean.append(r)
            if key not in {tuple((s[k] or "").strip() for k in keys) for s in scan}:
                unmatched += 1

    print(f"污染判定（标记列: {args.scan_flag}）: 污染 {len(tainted)} / 干净 {len(clean)}"
          + (f" / 未匹配扫描 {unmatched}" if unmatched else ""))

    group_cols = [c for c in (results[0].keys() if results else [])
                  if c not in keys and c not in ("seed",) and all(is_num(r[c]) for r in clean)] if clean else []
    arm_col = next((c for c in results[0].keys() if c.lower() in ("arm", "batch", "group", "named") and c not in keys), None)

    stats_rows = []
    if clean and arm_col:
        groups = {}
        for r in clean:
            groups.setdefault(r[arm_col], []).append(r)
        for g in sorted(groups):
            grp = groups[g]
            row = {arm_col: g, "n_clean": len(grp)}
            for c in group_cols:
                vals = [float(r[c]) for r in grp]
                row[f"{c}_mean"] = f"{statistics.mean(vals):.4f}"
                row[f"{c}_std"] = f"{statistics.stdev(vals):.4f}" if len(vals) > 1 else "0.0000"
            stats_rows.append(row)
        out_cols = list(stats_rows[0].keys()) if stats_rows else []
        if args.out and stats_rows:
            with open(args.out, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=out_cols)
                w.writeheader()
                w.writerows(stats_rows)
            print(f"OK 干净子集统计: {args.out}")
        if stats_rows:
            print("| " + " | ".join(out_cols) + " |")
            print("|" + "---|" * len(out_cols))
            for r in stats_rows:
                print("| " + " | ".join(str(r[c]) for c in out_cols) + " |")
    elif clean:
        print("干净子集无分组列可统计（未发现 arm/batch/group 列）")

    if tainted:
        print(f"污染行（标 tainted，不删除）：")
        for r in tainted[:10]:
            print(f"  TAINTED {dict((k, r.get(k)) for k in keys)}")
        if len(tainted) > 10:
            print(f"  ...另有 {len(tainted) - 10} 条")
    if unmatched:
        print(f"NOTE: {unmatched} 条结果行未在扫描中匹配到键，已按干净处理——请人工确认扫描覆盖完整。")
        return 1
    return 0


def is_num(s):
    try:
        float(s)
        return True
    except (TypeError, ValueError):
        return False


if __name__ == "__main__":
    raise SystemExit(main())
