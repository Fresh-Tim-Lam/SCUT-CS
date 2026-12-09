# -*- coding: utf-8 -*-
"""
软工 教材 施工：生成「候选 KP 清单 + 标题层级还原表」。

层级还原规则（把被 PDF 转换压平到 ## 的层级重新展开）：
  1 级  # 章标题
  2 级  ## 节 N.M        → 建 KP
  2 级  ## 小节 N.M.K    → 建 KP
  3 级  ## N. 列表项      → 不建 KP
  4 级  ## (N) / （N）细节项 → 不建 KP
  2 级  ## 元章节（小结/习题/…）→ 不建 KP
  ?     ## 其它（章封面、PART、页码残留）→ 待人工判定

输出: 实验对比\sg_headings\<文件名>.txt（每行: 行号 现级别 建议级别 类别 标题）
"""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MD = r"D:\AAA_Courses\软件工程概论\教材"
OUT = r"D:\AAA_Courses\实验对比\sg_headings"
HEAD = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
SUB = re.compile(r"^(\d+)\.(\d+)\.(\d+)\s+\S")
SEC = re.compile(r"^(\d+)\.(\d+)\s+\S")
ITEM = re.compile(r"^(\d+)\.\s*\S")
PAREN = re.compile(r"^[（(](\d+)[）)]\s*\S")
META = re.compile(r"^(小结|注释|建议阅读|习题|参考文献|前言|目录|教学建议|内容简介|序言|致谢)")
TOC_TAIL = re.compile(r"\s\d{1,3}\s*$")          # 目录条目：以页码结尾
PART = re.compile(r"^(PART|第\s*\d+\s*章\s*$)")


def classify(text, cur_level):
    if TOC_TAIL.search(text) and SEC.match(text):
        return "toc", cur_level            # 目录条目
    if META.match(text):
        return "meta", 2
    if SUB.match(text):
        return "subsec", 2
    if SEC.match(text):
        return "sec", 2
    if ITEM.match(text) and cur_level == 2:
        return "item", 3
    if PAREN.match(text) and cur_level == 2:
        return "subitem", 4
    if PART.match(text):
        return "part", 1
    return "other", None


def main():
    os.makedirs(OUT, exist_ok=True)
    files = sorted(f for f in os.listdir(MD) if f.endswith(".md"))
    summary = []
    for f in files:
        lines = open(os.path.join(MD, f), encoding="utf-8").read().splitlines()
        rows, cnt = [], {}
        for i, l in enumerate(lines, 1):
            m = HEAD.match(l)
            if not m:
                continue
            cur = len(m.group(1))
            kind, prop = classify(m.group(2), cur)
            cnt[kind] = cnt.get(kind, 0) + 1
            rows.append((i, cur, prop, kind, m.group(2)))
        with open(os.path.join(OUT, f.replace(".md", ".txt")), "w", encoding="utf-8") as fo:
            fo.write(f"# {f}  共 {len(rows)} 个标题\n")
            fo.write("# 行号\t现级\t建议级\t类别\t标题\n")
            for i, cur, prop, kind, t in rows:
                fo.write(f"{i}\t{cur}\t{prop if prop else '?'}\t{kind}\t{t}\n")
        kp = cnt.get("sec", 0) + cnt.get("subsec", 0)
        summary.append((f, len(rows), kp, cnt))
        print(f"{f:<44} 标题={len(rows):<4} KP候选={kp:<4} {cnt}")

    print("\n" + "=" * 90)
    tot_kp = sum(s[2] for s in summary)
    print(f"KP 候选合计 = {tot_kp}")
    print(f"输出目录: {OUT}")


if __name__ == "__main__":
    main()
