# -*- coding: utf-8 -*-
"""抽取页144-149三引擎 md 的同段文字与表格，供质量对比。"""
import os
import re

BASES = {
    "pipeline": r"D:\AAA_Courses\实验对比\scan1\数字通信原理\ocr\数字通信原理.md",
    "vlm": r"D:\AAA_Courses\实验对比\vlm_scan_144\数字通信原理\vlm\数字通信原理.md",
    "hybrid": r"D:\AAA_Courses\实验对比\hybrid_scan_144\数字通信原理\hybrid_auto\数字通信原理.md",
}
SENT = "唯一可译码"
for tag, p in BASES.items():
    md = open(p, encoding="utf-8").read()
    i = md.find(SENT)
    print("=" * 20, tag, "md len", len(md))
    if i >= 0:
        print("  ctx:", md[i - 150:i + 200].replace("\n", " "))
    else:
        print("  not found:", SENT)

print()
# 表格对比：扫描三引擎 md 中 table 数量
for tag, p in BASES.items():
    md = open(p, encoding="utf-8").read()
    tabs = re.findall(r"<table>.*?</table>", md, re.S)
    mds = re.findall(r"^\|.*\|$", md, re.M)
    dets = re.findall(r"<details>.*?</details>", md, re.S)
    print(tag, "html-tables:", len(tabs), "markdown-table-lines:", len(mds), "details:", len(dets))
