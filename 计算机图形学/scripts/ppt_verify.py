# -*- coding: utf-8 -*-
"""落位后校验：引用数 / 唯一性 / 存在性 / 体积 / 路径合规 / 渲染残留。"""
import os
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

KB = r"D:\AAA_Courses\计算机图形学"
MD_DIR = os.path.join(KB, "ppt")
IMG_DIR = os.path.join(KB, ".memoria", "images")
REF = re.compile(r"!\[[^\]]*\]\(<?([^)>\s]+)>?\)")

refs = []
for fn in sorted(os.listdir(MD_DIR)):
    if not fn.endswith(".md"):
        continue
    p = os.path.join(MD_DIR, fn)
    text = open(p, encoding="utf-8").read()
    lines = text.splitlines()
    r = REF.findall(text)
    refs += r
    missing = [x for x in r if not os.path.exists(os.path.join(IMG_DIR, os.path.basename(x)))]
    zero = [x for x in r if os.path.exists(os.path.join(IMG_DIR, os.path.basename(x)))
            and os.path.getsize(os.path.join(IMG_DIR, os.path.basename(x))) == 0]
    bad_path = [x for x in r if ".." in x or x.startswith("./")]
    html = [t for t in ("<!--", "<details", "<table", "<|") if t in text]
    print(f"{fn:<40} 行={len(lines):<5} 引用={len(r):<4} 缺失={len(missing):<3} "
          f"空文件={len(zero)} 路径违规={len(bad_path)} 残留={html if html else '无'}")

dup = [k for k, v in Counter(refs).items() if v > 1]
print(f"\n引用总数={len(refs)}  唯一引用={len(set(refs))}  重复引用={len(dup)}")
for d in dup:
    print(f"  ! 重复引用: {d}")
    for fn in sorted(os.listdir(MD_DIR)):
        if not fn.endswith(".md"):
            continue
        for i, l in enumerate(open(os.path.join(MD_DIR, fn), encoding="utf-8").read().splitlines(), 1):
            if os.path.basename(d) in l:
                print(f"      {fn}:{i}")
print(f"cgppt_* 实存文件={len([f for f in os.listdir(IMG_DIR) if f.startswith('cgppt_')])}")
