#!/usr/bin/env python3
"""存档重放：重跑命令，产物 sha256 对比登记值（零第三方依赖）

用法:
    python3 run_replay.py --cmd "python3 r48_surface.py" --file "out.csv" --sha <登记哈希> [--cwd DIR]

退出码: 0 哈希一致; 1 不一致或产物缺失; 2 用法/执行失败
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description="重放命令并对产物哈希")
    ap.add_argument("--cmd", required=True)
    ap.add_argument("--file", required=True, help="产物文件（相对 --cwd）")
    ap.add_argument("--sha", required=True, help="轮次文档登记的 sha256")
    ap.add_argument("--cwd", default=None)
    args = ap.parse_args(argv)

    r = subprocess.run(args.cmd, shell=True, cwd=args.cwd, capture_output=True)
    if r.returncode != 0:
        print(f"FAIL 重放命令执行失败（exit={r.returncode}）:")
        print(r.stderr.decode("utf-8", "replace")[-800:])
        return 2

    target = f"{args.cwd}/{args.file}" if args.cwd else args.file
    try:
        actual = sha256_file(target)
    except FileNotFoundError:
        print(f"FAIL 产物未生成: {target}")
        return 1

    want = args.sha.strip().lower()
    if actual == want:
        print(f"PASS 重放一致: {args.file} sha256={actual[:16]}… 与登记值相符")
        return 0
    print(f"FAIL 哈希不一致:")
    print(f"  登记值: {want}")
    print(f"  重放值: {actual}")
    print("先查环境（依赖/目录/数据），再查实现是否被改——两个哈希都留在报告里供人工判定。")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
