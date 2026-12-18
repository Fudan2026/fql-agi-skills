#!/usr/bin/env python3
"""NeuroAI 证据闭环 · 台账校验器（零第三方依赖，仅标准库）

用法:
    python3 ledger_check.py assertion <断言台账.csv>
    python3 ledger_check.py tension <张力台账.csv>

退出码:
    0  通过
    1  校验失败（逐行列出问题，按行号修复后重跑）
    2  用法错误或文件缺失
"""
from __future__ import annotations

import csv
import os
import re
import sys

ASSERTION_COLUMNS = [
    "A-ID", "来源", "机制臂", "原文主张", "前提_显式", "前提_隐含",
    "预测", "可观测量", "反例", "证据等级", "证据来源", "备注",
]
ASSERTION_REQUIRED = [
    "A-ID", "来源", "机制臂", "原文主张", "前提_显式",
    "预测", "可观测量", "反例", "证据等级",
]
TENSION_COLUMNS = [
    "T-ID", "涉及臂", "共同可观测量", "相反预测", "判别条件",
    "分诊结论", "分诊理由", "实验判定状态",
]
TENSION_REQUIRED = ["T-ID", "涉及臂", "共同可观测量", "相反预测",
                    "判别条件", "分诊结论", "实验判定状态"]

EVIDENCE_GRADES = {"Verified", "Preliminary", "TBD"}
TRIAGE_VALUES = {"真张力", "伪张力", "待分诊"}
JUDGE_VALUES = {"未判", "已判", "结论"}
ARM_TOKENS = {"H1", "H2", "H3", "跨臂"}
AID_RE = re.compile(r"^[A-Z]\d+-\d+$")
TID_RE = re.compile(r"^T\d+$")


def check_arms(value: str) -> bool:
    if value in ARM_TOKENS:
        return True
    parts = [p for p in re.split(r"[+/]", value) if p]
    return bool(parts) and all(p in {"H1", "H2", "H3"} for p in parts)


def load_rows(path: str):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        columns = reader.fieldnames or []
        rows = [(idx + 2, row) for idx, row in enumerate(reader)]
    return columns, rows


def validate(path: str, kind: str) -> list[str]:
    expected = ASSERTION_COLUMNS if kind == "assertion" else TENSION_COLUMNS
    required = ASSERTION_REQUIRED if kind == "assertion" else TENSION_REQUIRED
    id_col = "A-ID" if kind == "assertion" else "T-ID"
    id_re = AID_RE if kind == "assertion" else TID_RE

    errors: list[str] = []
    try:
        columns, rows = load_rows(path)
    except FileNotFoundError:
        return [f"文件不存在: {path}"]
    except UnicodeDecodeError as exc:
        return [f"文件不是合法 UTF-8: {path} ({exc})"]

    if sorted(columns) != sorted(expected):
        missing = [c for c in expected if c not in columns]
        extra = [c for c in columns if c not in expected]
        if missing:
            errors.append(f"表头缺少字段: {'、'.join(missing)}")
        if extra:
            errors.append(f"表头多余字段: {'、'.join(extra)}")
        if not columns:
            errors.append("表头为空，不是有效台账 CSV")
            return errors

    seen_ids: set[str] = set()
    for lineno, row in rows:
        rid = (row.get(id_col) or "").strip()
        where = f"第 {lineno} 行（{id_col}={rid or '空'}）"

        for col in required:
            if not (row.get(col) or "").strip():
                errors.append(f"{where}: 必填字段「{col}」为空")

        if rid:
            if not id_re.match(rid):
                errors.append(f"{where}: {id_col} 格式应为 {id_col[0]}<锚点号>-<序号>（如 A1-03 / T1）")
            if rid in seen_ids:
                errors.append(f"{where}: {id_col} 重复")
            seen_ids.add(rid)

        if kind == "assertion":
            grade = (row.get("证据等级") or "").strip()
            if grade and grade not in EVIDENCE_GRADES:
                errors.append(f"{where}: 证据等级「{grade}」不在 Verified/Preliminary/TBD 中（TBD 不得写作其他词）")
            if grade == "Verified" and not (row.get("证据来源") or "").strip():
                errors.append(f"{where}: Verified 必须给出独立证据链（证据来源为空）")
            arm = (row.get("机制臂") or "").strip()
            if arm and not check_arms(arm):
                errors.append(f"{where}: 机制臂「{arm}」应为 H1/H2/H3/跨臂或其组合")
        else:
            triage = (row.get("分诊结论") or "").strip()
            if triage and triage not in TRIAGE_VALUES:
                errors.append(f"{where}: 分诊结论「{triage}」不在 真张力/伪张力/待分诊 中")
            if triage == "伪张力" and not (row.get("分诊理由") or "").strip():
                errors.append(f"{where}: 伪张力必须写明分诊理由（如层级错配点）")
            state = (row.get("实验判定状态") or "").strip()
            if state and state not in JUDGE_VALUES:
                errors.append(f"{where}: 实验判定状态「{state}」不在 未判/已判/结论 中")
            arm = (row.get("涉及臂") or "").strip()
            if arm and not check_arms(arm):
                errors.append(f"{where}: 涉及臂「{arm}」应为 H1/H2/H3/跨臂或其组合")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] not in {"assertion", "tension"}:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    kind, path = argv[1], argv[2]
    if not os.path.isfile(path):
        print(f"FAIL [{kind}] 文件不存在: {path}", file=sys.stderr)
        return 2
    errors = validate(path, kind)
    if errors:
        print(f"FAIL [{kind}] {path}")
        for e in errors:
            print(f"  - {e}")
        return 1
    _, rows = load_rows(path)
    print(f"PASS [{kind}] {path}: {len(rows)} 条记录全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
