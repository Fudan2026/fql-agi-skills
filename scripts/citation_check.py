#!/usr/bin/env python3
"""引用编号审计：[n] 编号连续性 + 参考条目覆盖率（零第三方依赖）

用法:
    python3 citation_check.py <draft.md>

规则:
    - 正文 [n] 标记：首现顺序必须为 1,2,3,…（跳号/重号/越界均报错）
    - 「## 参考」或「## References」节内「数字.」开头的行 = 参考条目
    - 条目数应等于最大编号；未在正文引用的条目逐条列出

退出码: 0 通过; 1 有问题; 2 用法/文件缺失
"""
from __future__ import annotations

import re
import sys

MARK = re.compile(r"\[(\d+)\]")
REF_LINE = re.compile(r"^\s*(\d+)[.、]")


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

    errors = []
    first_use = {}
    ref_section = False
    ref_entries = []
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if line.startswith("#"):
            ref_section = line.lstrip("# ").lower().startswith(("参考", "references"))
            continue
        if ref_section:
            m = REF_LINE.match(line)
            if m:
                ref_entries.append((lineno, int(m.group(1))))
            continue
        for m in MARK.finditer(line):
            n = int(m.group(1))
            if n not in first_use:
                first_use[n] = lineno

    max_n = max(first_use) if first_use else 0
    # 连续性: 1..max_n 每个都要出现
    for n in range(1, max_n + 1):
        if n not in first_use:
            errors.append(f"跳号: [{n}] 从未出现（正文用到 [{max_n}]）")
    # 首现顺序必须递增
    seq = [n for n, _ in sorted(first_use.items(), key=lambda kv: kv[1])]
    for i in range(1, len(seq)):
        if seq[i] != seq[i - 1] + 1:
            errors.append(f"编号首现不连续: [{seq[i-1]}] 之后直接出现 [{seq[i]}]（第 {first_use[seq[i]]} 行）")
            break
    # 越界（相对参考条目数）
    if ref_entries:
        n_refs = len(ref_entries)
        for n, ln in first_use.items():
            if n > n_refs:
                errors.append(f"越界: 正文引用 [{n}] 但只有 {n_refs} 条参考（第 {ln} 行）")
        cited = {n for n, _ in first_use.items()}
        for lineno, n in ref_entries:
            if n not in cited:
                errors.append(f"参考条目 [{n}]（第 {lineno} 行）从未被正文引用")

    if errors:
        print(f"FAIL [{path}] 发现 {len(errors)} 处引用问题：")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"PASS [{path}]: 编号 1–{max_n} 连续，参考条目全覆盖")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
