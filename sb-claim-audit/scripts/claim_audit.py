#!/usr/bin/env python3
"""主张—证据审计：扫描 Markdown 草稿，标记「有主张词、无证据标记」的句子。

用法:
    python3 claim_audit.py <draft.md> [--strict]

规则:
    - 按行扫描，行内按 。；.;; 切句
    - 句子含主张词（证明/表明/显著/优于/有效/导致/因此/可见/证实…）
      且整句无证据标记（DOI/arXiv/图/表/csv/种子/来源/实测/http/编号/附录/章节）
      → 标记为「无证据支撑的主张」
    - --strict: 连问句与引用他人观点的句子也审

退出码: 0 无未支撑主张; 1 存在未支撑主张（逐条列出）; 2 用法/文件缺失
"""
from __future__ import annotations

import argparse
import re
import sys

CLAIM_WORDS = ["证明", "表明", "说明", "显著", "优于", "有效", "导致", "因此",
               "可见", "证实", "结果显示", "相比", "提升", "降低", "减少", "增加",
               "意味着", "充分说明", "毫无疑问", "显然"]
EVIDENCE_WORDS = ["DOI", "doi", "arXiv", ".csv", "种子", "来源",
                  "实测", "http", "附录", "章节", "编号", "结果文件",
                  "实验记录", "台账", "数据表"]
EVIDENCE_PATTERNS = [re.compile(r"表\s*\d"), re.compile(r"图\s*\d"),
                     re.compile(r"见图"), re.compile(r"见表")]


def has_evidence(sent: str) -> bool:
    if any(w in sent for w in EVIDENCE_WORDS):
        return True
    return any(p.search(sent) for p in EVIDENCE_PATTERNS)


def split_sentences(line: str):
    parts = re.split(r"(?<=[。；;])|(?<=\.)(?=\s|$)", line)
    return [p.strip() for p in parts if p.strip()]


def audit(path: str, strict: bool):
    flags = []
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.readlines()
    except FileNotFoundError:
        return None
    except UnicodeDecodeError:
        return "decode"

    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("|") or line.startswith(">") or line.startswith("- ["):
            continue  # 标题、表格、引用块、勾选项不审
        for sent in split_sentences(line):
            if not strict and (sent.endswith("？") or sent.endswith("?")):
                continue
            has_claim = any(w in sent for w in CLAIM_WORDS)
            has_evid = has_evidence(sent)
            if has_claim and not has_evid:
                flags.append((lineno, sent))
    return flags


def main(argv=None):
    ap = argparse.ArgumentParser(description="扫描草稿中无证据支撑的主张句")
    ap.add_argument("draft", help="Markdown 草稿路径")
    ap.add_argument("--strict", action="store_true", help="连问句也审")
    args = ap.parse_args(argv)

    result = audit(args.draft, args.strict)
    if result is None:
        print(f"FAIL 文件不存在: {args.draft}", file=sys.stderr)
        return 2
    if result == "decode":
        print(f"FAIL 非合法 UTF-8: {args.draft}", file=sys.stderr)
        return 2
    if not result:
        print(f"PASS 无未支撑主张: {args.draft}")
        return 0
    print(f"FAIL 发现 {len(result)} 处无证据支撑的主张：")
    for lineno, sent in result:
        print(f"  - 第 {lineno} 行: {sent}")
    print("修复方向：补证据标记（来源/图表/数值表/种子），或把主张降级为待验证假设。")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
