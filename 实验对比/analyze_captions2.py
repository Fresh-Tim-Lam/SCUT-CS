# -*- coding: utf-8 -*-
"""精细统计题注行的位置形态：
A=图后紧跟题注行(跳过空行与整个 <details> 块)
B=图前一行是题注行
C=图前 6 行内最近一条 '图X' 题注行
D=都没有
评估 alt 自动填充可行性。"""
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DIR = r"D:\AAA_Courses\实验对比\数通_hybrid_full\教材_new"
IMG_RE = re.compile(r"!\[[^\]]*\]\(\.memoria/images/([^)]+)\)")
CAP_RE = re.compile(r"^图\s*\d+(?:\.\d+){1,3}\s+.{1,50}$")


def next_nonempty_skip_details(lines, i):
    """从 i+1 开始，跳过空行与 <details>…</details> 块，返回首个非空行索引(或 None)。"""
    j = i + 1
    while j < len(lines):
        s = lines[j].strip()
        if not s:
            j += 1
            continue
        if s.startswith("<details>"):
            depth = 1
            j += 1
            while j < len(lines) and depth > 0:
                if "<details>" in lines[j]:
                    depth += 1
                if "</details>" in lines[j]:
                    depth -= 1
                j += 1
            continue
        return j
    return None


def prev_nonempty(lines, i):
    j = i - 1
    while j >= 0 and not lines[j].strip():
        j -= 1
    return j if j >= 0 else None


def main():
    stats = {"A": 0, "B": 0, "C": 0, "D": 0}
    total = 0
    for fn in sorted(os.listdir(DIR)):
        if not fn.endswith(".md"):
            continue
        with open(os.path.join(DIR, fn), encoding="utf-8") as f:
            lines = f.read().splitlines()
        for i, ln in enumerate(lines):
            if not IMG_RE.search(ln):
                continue
            total += 1
            got = None
            j = next_nonempty_skip_details(lines, i)
            if j is not None and CAP_RE.match(lines[j].strip()):
                stats["A"] += 1
                got = "A"
                continue
            # 图片引用后面常跟一行空白+题注：其实 A 已处理。看 B: 图前一行
            p = prev_nonempty(lines, i)
            if p is not None and CAP_RE.match(lines[p].strip()):
                stats["B"] += 1
                got = "B"
                continue
            # C: 图前 6 行内最近一条题注行
            for k in range(max(0, i - 6), i):
                if CAP_RE.match(lines[k].strip()):
                    stats["C"] += 1
                    got = "C"
                    break
            if got is None:
                stats["D"] += 1
    print(f"图片引用总数 {total}")
    for k in "ABCD":
        print(f"  {k}: {stats[k]} ({stats[k]/total*100:.1f}%)")


if __name__ == "__main__":
    main()
