#!/usr/bin/env python3
"""实验设计要素齐备性检查（零第三方依赖）

用法:
    python3 confound_check.py <design.md>

七要素（关键词命中即算有）: 基线 / 对照 / 种子 / 判定规则 / MDE / 参数快照 / 复现说明
退出码: 0 齐; 1 有缺项; 2 用法/文件缺失
"""
from __future__ import annotations

import argparse
import sys

ELEMENTS = [
    ("基线", ["基线", "baseline", "对照臂", "sgd"]),
    ("对照", ["对照", "控制变量", "消融", "ablation", "控制组"]),
    ("种子", ["种子", "seed", "随机数", "random"]),
    ("判定规则", ["判定规则", "判据", "h0", "零假设", "判定卡"]),
    ("MDE", ["mde", "最小可检测", "效应量", "等效界"]),
    ("参数快照", ["参数快照", "超参", "配置", "snapshot", "超参数"]),
    ("复现说明", ["复现", "重放", "可重放", "同种子", "reproduc"]),
]


def main(argv=None):
    ap = argparse.ArgumentParser(description="实验设计七要素齐备性检查")
    ap.add_argument("design", help="设计/预注册 Markdown 文稿")
    args = ap.parse_args(argv)

    try:
        with open(args.design, encoding="utf-8") as fh:
            text = fh.read().lower()
    except FileNotFoundError:
        print(f"FAIL 文件不存在: {args.design}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f"FAIL 非合法 UTF-8: {args.design}", file=sys.stderr)
        return 2

    missing = []
    for name, keywords in ELEMENTS:
        if not any(k in text for k in keywords):
            missing.append(name)

    print(f"要素检查（{args.design}）")
    for name, _ in ELEMENTS:
        print(f"  {'✓' if name not in missing else '✗'} {name}")
    if missing:
        print(f"FAIL 缺 {len(missing)} 项: {'、'.join(missing)}")
        print("优先补：判定规则 与 MDE（缺这两项 = 先跑后补的高危信号）。")
        return 1
    print("PASS 七要素齐备")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
