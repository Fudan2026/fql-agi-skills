#!/usr/bin/env python3
"""论文分诊台账校验器（零第三方依赖）

用法:
    python3 triage_check.py <分诊台账.csv>

校验:
    - 表头: paper_id, title, verdict, reason, tags
    - verdict ∈ {核心相关, 边缘, 不相关}
    - tags 分号分隔且 ⊆ {CLS, sparse, EWC, other, none}
    - 核心/边缘: tags 非空且不含 none; 不相关: tags 必须为 none
    - reason 非空（不相关也要给理由）

退出码: 0 通过; 1 校验失败; 2 用法/文件缺失
"""
from __future__ import annotations

import csv
import sys

COLUMNS = ["paper_id", "title", "verdict", "reason", "tags"]
VERDICTS = {"核心相关", "边缘", "不相关"}
TAGS = {"CLS", "sparse", "EWC", "other", "none"}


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
        where = f"第 {lineno} 行（paper_id={row.get('paper_id', '')}）"
        pid = (row.get("paper_id") or "").strip()
        if not pid:
            errors.append(f"{where}: paper_id 为空")
        elif pid in seen:
            errors.append(f"{where}: paper_id 重复")
        seen.add(pid)
        if not (row.get("title") or "").strip():
            errors.append(f"{where}: title 为空")
        verdict = (row.get("verdict") or "").strip()
        if verdict not in VERDICTS:
            errors.append(f"{where}: verdict「{verdict}」不在 核心相关/边缘/不相关 中")
        reason = (row.get("reason") or "").strip()
        if not reason:
            errors.append(f"{where}: reason 为空（不相关也要给理由）")
        tags_raw = (row.get("tags") or "").strip()
        tags = [t.strip() for t in tags_raw.split(";") if t.strip()]
        bad = [t for t in tags if t not in TAGS]
        if bad:
            errors.append(f"{where}: 标签 {bad} 不在词表 {sorted(TAGS)} 中")
        if verdict == "不相关":
            if tags != ["none"]:
                errors.append(f"{where}: 不相关论文 tags 应为 none")
        else:
            if not tags or "none" in tags:
                errors.append(f"{where}: {verdict} 论文 tags 须含至少一个机制标签且不含 none")

    if errors:
        print(f"FAIL [{path}]")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"PASS [{path}]: {len(rows)} 条分诊记录全部通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
