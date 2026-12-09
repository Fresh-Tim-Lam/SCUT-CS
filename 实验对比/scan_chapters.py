# -*- coding: utf-8 -*-
"""找计算机网络式正文章边界：## X.1 <非.非数字开头文本>。用法 scan_chapters.py <md>"""
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
pat = re.compile(r"^##\s+(\d+)\.1\s+([^.\d].*)$")
# 找正文起点：第一个无页码尾的 X.1
found = []
in_body = False
for i, ln in enumerate(lines):
    if re.search(r"\d$", ln.strip()) and ln.strip().startswith("## "):
        continue  # 目录条目（行尾数字页码）
    m = pat.match(ln.strip())
    if m:
        ch = int(m.group(1))
        if found and ch <= found[-1][0]:
            continue  # 已见过的章（目录残留按页码尾过滤不完全时）
        found.append((ch, m.group(2).strip(), i))
print(f"章边界 {len(found)} 个: {[c for c, _, _ in found]}")
for ch, title, i in found:
    print(f"  第{ch}章 @行{i}: {title[:40]}")
