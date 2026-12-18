#!/usr/bin/env python3
"""产物哈希登记（零第三方依赖）

用法:
    python3 hash_register.py <file1> [file2 ...]

输出: sha256 <哈希> ｜ <文件路径>（可直接粘进轮次文档登记）
退出码: 0 全部成功; 2 有文件缺失
"""
from __future__ import annotations

import hashlib
import sys


def main(argv=None):
    if not argv:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    missing = []
    for path in argv:
        try:
            h = hashlib.sha256()
            with open(path, "rb") as fh:
                for chunk in iter(lambda: fh.read(65536), b""):
                    h.update(chunk)
            print(f"sha256 {h.hexdigest()} ｜ {path}")
        except FileNotFoundError:
            print(f"MISSING {path}")
            missing.append(path)
    if missing:
        print(f"FAIL 缺失 {len(missing)} 个文件", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
