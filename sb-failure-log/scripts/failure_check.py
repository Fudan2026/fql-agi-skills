#!/usr/bin/env python3
"""失败台账校验器（零第三方依赖）

用法:
    python3 failure_check.py <失败台账.csv>

校验:
    - 表头: F-ID, 日期, 现象, 推断, 是否影响结论, 关联臂, 备注
    - F-ID 格式 F<数字> 且唯一; 日期格式 YYYY-MM-DD
    - 现象/推断 必填; 是否影响结论 ∈ {是, 否, 待定}
    - 「是」时备注必填（说明影响哪条结论）
    - 关联臂 ∈ {H1, H2, H3, 组合, 无}

退出码: 0 通过; 1 校验失败; 2 用法/文件缺失
"""
from __future__ import annotations

import csv
import re
import sys

COLUMNS = ["F-ID", "日期", "现象", "推断", "是否影响结论", "关联臂", "备注"]
IMPACT = {"是", "否", "待定"}
ARMS = {"H1", "H2", "H3", "组合", "无"}
FID_RE = re.compile(r"^F\d+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def main(argv=None):
    if len(argv) != 1:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path = argv[0]
    try:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            columns = reader.fieldnames or []
            rows = [(i + 2, r) for i, r in enumerate(reader)]
    except FileNotFoundError:
        print(f"FAIL 文件不存在: {path}", file=sys.stderr)
        return 2

    errors = []
    if sorted(columns) != sorted(COLUMNS):
        errors.append(f"表头应为 {COLUMNS}，实际: {columns}")
        print(f"FAIL [{path}]")
        for e in errors:
            print(f"  - {e}")
        return 1

    seen = set()
    for lineno, row in rows:
        where = f"第 {lineno} 行（F-ID={row.get('F-ID', '')}）"
        fid = (row.get("F-ID") or "").strip()
        if not fid:
            errors.append(f"{where}: F-ID 为空")
        elif not FID_RE.match(fid):
            errors.append(f"{where}: F-ID 格式应为 F<数字>（如 F1）")
        elif fid in seen:
            errors.append(f"{where}: F-ID 重复")
        seen.add(fid)

        date = (row.get("日期") or "").strip()
        if date and not DATE_RE.match(date):
            errors.append(f"{where}: 日期格式应为 YYYY-MM-DD")

        for col in ("现象", "推断"):
            if not (row.get(col) or "").strip():
                errors.append(f"{where}: {col} 为空（现象与推断必须分栏写）")

        impact = (row.get("是否影响结论") or "").strip()
        if impact not in IMPACT:
            errors.append(f"{where}: 是否影响结论「{impact}」不在 是/否/待定 中")
        note = (row.get("备注") or "").strip()
        if impact == "是" and not note:
            errors.append(f"{where}: 影响结论=「是」时备注必填（说明影响哪条结论）")

        arm = (row.get("关联臂") or "").strip()
        if arm and arm not in ARMS:
            errors.append(f"{where}: 关联臂「{arm}」不在 {sorted(ARMS)} 中")

    if errors:
        print(f"FAIL [{path}]")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"PASS [{path}]: {len(rows)} 条失败记录全部通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
