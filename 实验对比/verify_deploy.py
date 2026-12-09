# -*- coding: utf-8 -*-
"""验证落位后：教材/*.md 的 .memoria/images 引用是否全部存在。"""
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BOOK = sys.argv[1] if len(sys.argv) > 1 else r"D:\AAA_Courses\数字通信原理"
MD_DIR = os.path.join(BOOK, "教材")
IMG_DIR = os.path.join(BOOK, ".memoria", "images")
REF = re.compile(r"!\[[^\]]*\]\(\.memoria/images/([^)]+)\)")

files = set(os.listdir(IMG_DIR))
total = 0
miss = []
per_file = []
for fn in sorted(os.listdir(MD_DIR)):
    if not fn.endswith(".md"):
        continue
    with open(os.path.join(MD_DIR, fn), encoding="utf-8") as f:
        text = f.read()
    refs = REF.findall(text)
    total += len(refs)
    n_alt = len([r for r in text.splitlines() if re.search(r"!\[[^\]]+\]\(\.memoria/images/", r)])
    missing = [r for r in refs if r not in files]
    per_file.append((fn, len(refs), n_alt, len(missing)))
    miss.extend(missing)
print(f"总引用 {total}，缺失 {len(miss)}")
for fn, n, alt, m in per_file:
    print(f"  {fn}: refs={n} alt={alt} miss={m}")
print("旧图目录文件数:", len(files))
