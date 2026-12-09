# -*- coding: utf-8 -*-
"""将 ppt1 的 58 张 png 按页序重命名复制为 0001.png..0058.png（假设：下载.png=第1页，(N)递增）。
用法: prepare_ppt.py <src_dir> <dst_dir> [max_n]"""
import os
import re
import shutil
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

src = sys.argv[1]
dst = sys.argv[2]
max_n = int(sys.argv[3]) if len(sys.argv) > 3 else 9999
os.makedirs(dst, exist_ok=True)
# 收集: 无编号的 下载.png 视为第1页；下载 (N).png 序号 N 从 2 起
files = {}
plain = None
for fn in os.listdir(src):
    if not fn.lower().endswith(".png"):
        continue
    if fn == "下载.png":
        plain = fn
        continue
    m = re.match(r"^下载 \(([0-9]+)\)\.png$", fn)
    if m:
        files[int(m.group(1))] = fn
    else:
        print("无法识别:", fn)
ordered = []
if plain:
    ordered.append(plain)
ordered += [files[k] for k in sorted(files)]
print(f"总页数 {len(ordered)}")
for i, fn in enumerate(ordered, 1):
    if i > max_n:
        break
    dst_name = f"{i:04d}.png"
    shutil.copy2(os.path.join(src, fn), os.path.join(dst, dst_name))
print("输出到", dst)
