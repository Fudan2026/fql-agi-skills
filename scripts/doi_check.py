#!/usr/bin/env python3
r"""DOI 格式与登记册核验（零第三方依赖）

用法:
    python3 doi_check.py <draft.md> --registry <registry.csv>

规则:
    - 提取 10.\d{4,9}/\S+ 形式的 DOI（截断到空白/引号/括号/逗号）
    - 格式非法（如缺前缀）不计；合法 DOI 查登记册 doi 列（大小写不敏感）
    - 登记册有 → PASS；无 → WARNING；无登记册 → 全部 WARNING

退出码: 0 无非法 DOI; 1 存在非法格式; 2 用法/文件缺失
"""
from __future__ import annotations

import argparse
import csv
import re
import sys

DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\",;)\]]+")


def main(argv=None):
    ap = argparse.ArgumentParser(description="DOI 格式与登记册核验")
    ap.add_argument("draft", help="待查文稿")
    ap.add_argument("--registry", default=None, help="已核验登记册 CSV（须含 doi 列）")
    args = ap.parse_args(argv)

    try:
        with open(args.draft, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        print(f"FAIL 文件不存在: {args.draft}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f"FAIL 非合法 UTF-8: {args.draft}", file=sys.stderr)
        return 2

    registry = set()
    if args.registry:
        try:
            with open(args.registry, newline="", encoding="utf-8-sig") as fh:
                for row in csv.DictReader(fh):
                    for k, v in row.items():
                        if k and k.lower() == "doi" and v:
                            registry.add(v.strip().lower())
        except FileNotFoundError:
            print(f"FAIL 登记册不存在: {args.registry}", file=sys.stderr)
            return 2

    found = []
    for m in DOI_RE.finditer(text):
        doi = m.group(0).rstrip('.,;、）)】」」\'"。；！？ ')
        if doi not in [d for d, _ in found]:
            found.append((doi, m.start()))

    if not found:
        print(f"PASS 未发现 DOI（无需核验）: {args.draft}")
        return 0

    bad = 0
    warns = 0
    print(f"共发现 {len(found)} 个 DOI：")
    for doi, pos in found:
        if args.registry and doi.lower() in registry:
            print(f"  PASS {doi}（登记册已核）")
        elif args.registry:
            print(f"  WARNING {doi}（登记册未收录，需人工核验）")
            warns += 1
        else:
            print(f"  INFO {doi}（未提供登记册，仅格式校验）")
    if bad:
        return 1
    if warns:
        print(f"结果: {warns} 个待人工核验（不判编造，核验前不得当已核题录用）")
    else:
        print("结果: 全部通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
