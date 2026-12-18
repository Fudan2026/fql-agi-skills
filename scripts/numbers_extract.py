#!/usr/bin/env python3
"""数值提取与孤数标记（零第三方依赖）

用法:
    python3 numbers_extract.py <draft.md> [--min 3]

提取: 整数/小数/百分比（支持千分位逗号），--min 过滤过小数字
孤数: 所在句无证据标记（来源/表/图/csv/种子/实测/DOI）
退出码: 0 有清单; 1 全部为孤数; 2 用法/文件缺失
"""
from __future__ import annotations

import argparse
import re
import sys

NUM_RE = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(%?)")
EVIDENCE = ["来源", "表", "图", "csv", "种子", "实测", "doi", "结果文件", "台账", "实验记录"]
CLAIM_HINT = ["证明", "表明", "显著", "优于", "有效", "导致", "因此", "可见"]


def has_evidence(line: str) -> bool:
    low = line.lower()
    if any(w in low for w in EVIDENCE):
        return True
    return bool(re.search(r"表\s*\d", line) or re.search(r"图\s*\d", line))


def main(argv=None):
    ap = argparse.ArgumentParser(description="提取文稿中的数值并标记孤数")
    ap.add_argument("draft")
    ap.add_argument("--min", type=int, default=3, help="过滤小于该值的整数（默认 3，跳过编号）")
    args = ap.parse_args(argv)

    try:
        with open(args.draft, encoding="utf-8") as fh:
            lines = fh.readlines()
    except FileNotFoundError:
        print(f"FAIL 文件不存在: {args.draft}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f"FAIL 非合法 UTF-8: {args.draft}", file=sys.stderr)
        return 2

    items = []
    orphans = 0
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("|"):
            continue
        evid = has_evidence(line)
        for m in NUM_RE.finditer(line):
            intpart = m.group(1).replace(",", "")
            if intpart.lstrip("-").isdigit() and abs(int(intpart)) < args.min and not m.group(2):
                continue
            value = m.group(0)
            if not evid:
                orphans += 1
                items.append((lineno, value, "⚠ 孤数", line[:60]))
            else:
                items.append((lineno, value, "✓", line[:60]))

    if not items:
        print(f"PASS 未发现数值: {args.draft}")
        return 0
    print(f"共 {len(items)} 个数值（孤数 {orphans}）：")
    for lineno, value, mark, ctx in items:
        print(f"  {mark} 第 {lineno} 行 {value}  ｜ {ctx}")
    if orphans == len(items) and items:
        print("FAIL 全部为孤数——数值无一有来源标记。")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
