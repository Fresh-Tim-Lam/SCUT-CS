# -*- coding: utf-8 -*-
"""按施工规则给 软工 教材 的 ## 标题分类，估算 KP 规模，并列出排除项。"""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MD = r"D:\AAA_Courses\软件工程概论\教材"
HEAD = re.compile(r"^##\s+(.+?)\s*$")
SEC = re.compile(r"^(\d+)\.(\d+)\s+\S")            # 节    1.1 xxx
SUB = re.compile(r"^(\d+)\.(\d+)\.(\d+)\s+\S")     # 小节  1.1.1 xxx
ITEM = re.compile(r"^(\d+)\.\s*\S")                # 列表项 1. xxx
PAREN = re.compile(r"^\((\d+)\)\s*\S")             # 细节项 (1) xxx
META = re.compile(r"^(小结|注释|建议阅读|习题|参考文献|前言|目录|教学建议|内容简介|序|附录)")


def main():
    files = sorted(f for f in os.listdir(MD) if f.endswith(".md"))
    tot = {"sub": 0, "sec": 0, "item": 0, "paren": 0, "meta": 0, "other": 0}
    print(f"{'文件':<42}{'小节':>6}{'节':>5}{'列表项':>7}{'细节项':>7}{'元章节':>7}{'其它':>6}{'拟建KP':>7}")
    print("=" * 96)
    for f in files:
        c = dict.fromkeys(tot, 0)
        others = []
        for line in open(os.path.join(MD, f), encoding="utf-8"):
            m = HEAD.match(line)
            if not m:
                continue
            t = m.group(1)
            if META.match(t):
                c["meta"] += 1
            elif SUB.match(t):
                c["sub"] += 1
            elif SEC.match(t):
                c["sec"] += 1
            elif ITEM.match(t):
                c["item"] += 1
            elif PAREN.match(t):
                c["paren"] += 1
            else:
                c["other"] += 1
                others.append(t)
        for k in tot:
            tot[k] += c[k]
        print(f"{f:<42}{c['sub']:>6}{c['sec']:>5}{c['item']:>7}{c['paren']:>7}"
              f"{c['meta']:>7}{c['other']:>6}{c['sub'] + c['sec']:>7}")
        if others:
            print(f"      ↳ 其它标题样例: {others[:4]}")
    print("=" * 96)
    print(f"合计 小节={tot['sub']} 节={tot['sec']} 列表项={tot['item']} 细节项={tot['paren']} "
          f"元章节={tot['meta']} 其它={tot['other']}")
    print(f"→ 拟建 KP（小节+节）= {tot['sub'] + tot['sec']}")


if __name__ == "__main__":
    main()
