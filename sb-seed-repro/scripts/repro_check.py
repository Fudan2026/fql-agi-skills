#!/usr/bin/env python3
"""种子可复现性检查器：把一条命令跑两遍，验证输出逐字节一致。

用法:
    python3 repro_check.py --cmd "python3 exp.py --seed 7" [--files "a.csv,b.md"] [--cwd DIR]

行为:
    - 子进程中执行命令两次，捕获 stdout/stderr
    - 若指定 --files，在每次运行后读取指定文件内容一并比较
    - 一致 → PASS；不一致 → FAIL 并给出首个差异位置

退出码: 0 一致; 1 不一致; 2 用法/执行错误
"""
from __future__ import annotations

import argparse
import subprocess
import sys


def run_once(cmd, cwd):
    return subprocess.run(cmd, shell=True, cwd=cwd,
                          capture_output=True)


def read_files(paths, cwd):
    out = {}
    for p in paths:
        try:
            with open(f"{cwd}/{p}" if cwd else p, "rb") as fh:
                out[p] = fh.read()
        except FileNotFoundError:
            out[p] = None
    return out


def first_diff(a: bytes, b: bytes) -> int:
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b))


def main(argv=None):
    ap = argparse.ArgumentParser(description="命令跑两遍，验证输出逐字节一致")
    ap.add_argument("--cmd", required=True, help="要执行的命令（shell）")
    ap.add_argument("--files", default="", help="逗号分隔的产物文件列表（相对 --cwd）")
    ap.add_argument("--cwd", default=None)
    args = ap.parse_args(argv)

    files = [f for f in args.files.split(",") if f]
    r1 = run_once(args.cmd, args.cwd)
    if r1.returncode != 0:
        print(f"FAIL 首次执行即失败（exit={r1.returncode}）:\n{r1.stderr.decode('utf-8', 'replace')[-500:]}")
        return 2
    f1 = read_files(files, args.cwd)

    r2 = run_once(args.cmd, args.cwd)
    if r2.returncode != 0:
        print(f"FAIL 第二次执行失败（exit={r2.returncode}）:\n{r2.stderr.decode('utf-8', 'replace')[-500:]}")
        return 2
    f2 = read_files(files, args.cwd)

    problems = []
    if r1.stdout != r2.stdout:
        i = first_diff(r1.stdout, r2.stdout)
        problems.append(f"stdout 在第 {i} 字节起不一致: {r1.stdout[i:i+60]!r} vs {r2.stdout[i:i+60]!r}")
    if r1.stderr != r2.stderr:
        problems.append("stderr 不一致")
    for p in files:
        if f1[p] != f2[p]:
            problems.append(f"文件 {p} 内容不一致")

    if problems:
        print("FAIL 不可复现：")
        for pr in problems:
            print(f"  - {pr}")
        return 1
    print(f"PASS 两次运行逐字节一致（stdout {len(r1.stdout)} 字节"
          + (f" + {len(files)} 个文件" if files else "") + "）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
