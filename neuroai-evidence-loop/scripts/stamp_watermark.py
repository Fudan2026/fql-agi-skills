#!/usr/bin/env python3
"""复麒麟AGI · 交付物水印工具（零第三方依赖，仅标准库）

用法:
    python3 stamp_watermark.py <文件.md> [更多文件...]

行为:
    - 在文末追加复麒麟AGI 水印行；已含水印则跳过（幂等，重复执行不重复加）。
    - 仅处理常规文本文件；台账 CSV 不加水印（表头结构受 ledger_check.py 保护）。

退出码:
    0  全部成功（含幂等跳过）
    1  某文件处理失败（非 UTF-8 等）
    2  用法错误或文件缺失
"""
from __future__ import annotations

import os
import sys

WATERMARK = "—— 复麒麟AGI · NeuroAI 证据闭环 · 本产物由复麒麟AGI 科研技能生成 ——"
BRAND = "复麒麟AGI"


def stamp(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return "missing"
    except UnicodeDecodeError:
        return "decode"
    if WATERMARK in text:
        return "skip"
    with open(path, "a", encoding="utf-8") as fh:
        if text and not text.endswith("\n"):
            fh.write("\n")
        fh.write("\n" + WATERMARK + "\n")
    return "stamped"


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    failures = 0
    missing = 0
    for path in argv[1:]:
        if not os.path.isfile(path):
            print(f"FAIL 文件不存在: {path}")
            failures += 1
            missing += 1
            continue
        result = stamp(path)
        if result == "decode":
            print(f"FAIL 非合法 UTF-8，跳过: {path}")
            failures += 1
        elif result == "skip":
            print(f"SKIP 已含水印，幂等跳过: {path}")
        else:
            print(f"STAMP 已加盖复麒麟AGI 水印: {path}")
    if missing and missing == len(argv[1:]):
        return 2
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
