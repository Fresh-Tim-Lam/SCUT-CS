# -*- coding: utf-8 -*-
"""扫描 md 正文区标题序列（目录区带页码，正文不带）。用法: scan_titles.py <md>"""
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
# 目录条目行尾带页码/含省略号；正文标题不带。简单取全部标题行，人工区分两区
pat = re.compile(r"^##\s+(第\s*\d+\s*章|\d+\.\d+|\d+\.\d+\.\d+)\s*(\S.*)?$")
for i, ln in enumerate(lines):
    m = pat.match(ln)
    if m:
        print(f"{i}: {m.group(1)} {m.group(2) or ''}".rstrip())
