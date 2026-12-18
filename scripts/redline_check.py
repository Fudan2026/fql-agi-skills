#!/usr/bin/env python3
"""红线词与综述腔检查（AUDIT A6/A7 机器化，零第三方依赖）

用法:
    python3 redline_check.py <draft.md>

A7 红线词: 自主发现 / 博士团队水平 / 机制已证明 / 已证明 / 完全解决 / 首次发现 / 颠覆性 / 原创性突破 / 历史性
A6 综述腔: 综上所述 / 总而言之 / 不难看出 / 由此可见 / 具有重要意义 / 提供了新思路 / 值得深入研究

退出码: 0 无违规; 1 有违规; 2 用法/文件缺失
"""
from __future__ import annotations

import argparse
import sys

REDLINE = ["自主发现", "博士团队水平", "机制已证明", "已证明", "完全解决", "首次发现", "颠覆性", "原创性突破", "历史性"]
VERBOSE = ["综上所述", "总而言之", "不难看出", "由此可见", "具有重要意义", "提供了新思路", "值得深入研究"]


def main(argv=None):
    if len(argv) != 1:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path = argv[0]
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.readlines()
    except FileNotFoundError:
        print(f"FAIL 文件不存在: {path}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f"FAIL 非合法 UTF-8: {path}", file=sys.stderr)
        return 2

    hits = []
    forbidden_section = False
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            forbidden_section = "不能写进论文" in line
            continue
        if line.startswith("**不能写进论文"):
            forbidden_section = True
            continue
        if line.startswith("#") or line.startswith("**") and not line.startswith("**不能写进论文"):
            forbidden_section = False
        if forbidden_section or line.startswith("- ["):
            continue  # 禁列区与自检勾选项：红线词在此出现属「展示合规」，豁免
        for w in REDLINE:
            if w in line:
                hits.append((lineno, "A7 红线", w, line))
        for w in VERBOSE:
            if w in line:
                hits.append((lineno, "A6 综述腔", w, line))

    if hits:
        print(f"FAIL [{path}] 发现 {len(hits)} 处：")
        for lineno, kind, w, line in hits:
            print(f"  - 第 {lineno} 行 [{kind}: {w}] {line[:70]}")
        print("处置：A7 记违规并删除；A6 整段重写。")
        return 1
    print(f"PASS [{path}]: 无红线词、无综述腔")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
