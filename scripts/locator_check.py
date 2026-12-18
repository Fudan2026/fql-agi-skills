#!/usr/bin/env python3
"""断言台账 locator/hash 核验（零第三方依赖）

用法:
    python3 locator_check.py <assertions.md>

校验（Markdown 管道表，按 ledger/assertions.schema.md）:
    - id 格式: A-<域>-<两位数字>（如 A-CLS-01），唯一
    - status ∈ {Verified, Preliminary, TBD}（允许括号后缀，如「Verified（否证）」）
    - Verified → locator 必填且非 none
    - Preliminary → derived_from 必填且非 none
    - TBD → locator 应为 none（或空）
    - asof 格式 YYYY-MM-DD

退出码: 0 通过; 1 校验失败; 2 用法/文件缺失
"""
from __future__ import annotations

import re
import sys

ID_RE = re.compile(r"^A-[A-Z]{2,4}-\d{2}$")
STATUS_RE = re.compile(r"^(Verified|Preliminary|TBD)")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def cells(line: str):
    parts = [p.strip() for p in line.strip().strip("|").split("|")]
    return parts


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

    errors = []
    seen = set()
    rows = 0
    for lineno, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        if not line.startswith("|"):
            continue
        c = cells(line)
        if len(c) < 9 or set(c[0]) <= {"-", " ", ":"}:
            continue  # 表头分隔行
        if c[0] == "id":
            continue  # 表头
        rows += 1
        if len(c) != 9:
            errors.append(f"第 {lineno} 行: 列数={len(c)}（应为 9）——单元格内可能含未转义的 |，该行跳过细查")
            continue
        rid, claim, premise, counter, locator, status, derived, asof, by = c
        where = f"第 {lineno} 行（{rid or '无ID'}）"

        if not ID_RE.match(rid):
            errors.append(f"{where}: id 格式应为 A-<域>-<两位数字>（如 A-CLS-01）")
        elif rid in seen:
            errors.append(f"{where}: id 重复")
        seen.add(rid)

        m = STATUS_RE.match(status.strip())
        if not m:
            errors.append(f"{where}: status「{status}」不在 Verified/Preliminary/TBD 中")
            continue
        st = m.group(1)
        locator = locator.strip()
        derived = derived.strip()

        if st == "Verified" and (not locator or locator.lower() == "none"):
            errors.append(f"{where}: Verified 必须有 locator（当前: {locator or '空'}）")
        if st == "Preliminary" and (not derived or derived.lower() == "none"):
            errors.append(f"{where}: Preliminary 必须有 derived_from（当前: {derived or '空'}）")
        if st == "TBD" and locator and locator.lower() != "none":
            errors.append(f"{where}: TBD 不应有 locator（当前: {locator}）——若已有证据应升格并记录")
        if asof.strip() and not DATE_RE.match(asof.strip()):
            errors.append(f"{where}: asof 格式应为 YYYY-MM-DD（当前: {asof}）")

    if errors:
        print(f"FAIL [{path}] {rows} 行中发现 {len(errors)} 处问题：")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"PASS [{path}]: {rows} 条断言全部通过（locator/derived_from/status 合规）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
