# -*- coding: utf-8 -*-
"""列出 md 指定行之后的标题行。用法: scan_headings.py <md> <start_line>"""
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
start = int(sys.argv[2]) if len(sys.argv) > 2 else 0
pat = re.compile(r"^(#{1,4})\s+(.*)$")
for i, ln in enumerate(lines, 1):
    if i <= start:
        continue
    m = pat.match(ln.strip())
    if m and len(m.group(1)) <= 3:
        print(f"{i}: {m.group(1)} {m.group(2)[:50]}")
