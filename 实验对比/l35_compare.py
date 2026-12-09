# -*- coding: utf-8 -*-
"""第五讲重建前后对比 + 各讲 content_list 中曾被旧重建器丢弃的元素统计。"""
import collections
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

S = r"D:\AAA_Courses\实验对比\图形学_ppt_stage\v2\segments"
OLD = r"D:\AAA_Courses\实验对比\图形学_ppt_backup"
NEW = r"D:\AAA_Courses\实验对比\图形学_ppt_stage\v2\md"
FENCE = "`" * 3


def stat(p):
    t = open(p, encoding="utf-8").read()
    return {
        "字符": len(t), "行": len(t.splitlines()),
        "h2": len(re.findall(r"(?m)^## ", t)),
        "h3": len(re.findall(r"(?m)^### ", t)),
        "图片": len(re.findall(r"!\[", t)),
        "代码块": len(re.findall(r"(?m)^" + FENCE, t)) // 2,
        "引用块": len(re.findall(r"(?m)^> ", t)),
        "公式": len(re.findall(r"\$", t)),
        "管道表行": len(re.findall(r"(?m)^\|", t)),
    }


def main():
    print("六份课件：知识库现状 vs 重建产物")
    print("  文件                                 字符   行   图  代码块 引用块")
    for f in sorted(os.listdir(NEW)):
        if not f.endswith(".md"):
            continue
        a = stat(os.path.join(OLD, f)) if os.path.exists(os.path.join(OLD, f)) else None
        b = stat(os.path.join(NEW, f))
        av = f"{a['字符']}/{a['行']}" if a else "新增"
        print(f"  {f[:34]:<36} 旧 {av:<12} 新 {b['字符']}/{b['行']:<6} "
              f"图 {b['图片']:<4} 代码块 {b['代码块']:<3} 引用块 {b['引用块']}")

    print("\n各讲 content_list 中被旧重建器丢弃的元素（chart / code / aside_text / text_level=1）：")
    for stem in ["Lecture1", "Lecture2", "Lecture3", "Lecture4", "Lecture5",
                 "4- Line Segment and Polygon Scan Conversion"]:
        c, lv, pages = collections.Counter(), 0, set()
        for d in glob.glob(os.path.join(S, stem + "_seg_*")):
            for cl in glob.glob(os.path.join(d, "**", "*_content_list.json"), recursive=True):
                for it in json.load(open(cl, encoding="utf-8")):
                    c[it.get("type")] += 1
                    pages.add(it.get("page_idx"))
                    if it.get("type") == "text" and it.get("text_level") == 1:
                        lv += 1
        segs = len(glob.glob(os.path.join(S, stem + "_seg_*")))
        print(f"  {stem[:44]:<46} 段={segs} chart={c.get('chart', 0):<3} "
              f"code={c.get('code', 0):<3} aside={c.get('aside_text', 0):<3} text_level1={lv}")


if __name__ == "__main__":
    main()
