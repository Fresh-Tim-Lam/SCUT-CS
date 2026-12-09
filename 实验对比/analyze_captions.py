# -*- coding: utf-8 -*-
"""统计教材_new 各 md 中，图片引用后紧邻(跳过空行)的首个非空行是否形如题注行('图 X.Y.Z ...')，
评估自动填充 alt 的可行性。"""
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DIR = r"D:\AAA_Courses\实验对比\数通_hybrid_full\教材_new"
IMG_RE = re.compile(r"!\[[^\]]*\]\(\.memoria/images/([^)]+)\)")
CAP_RE = re.compile(r"^图\s*\d+(?:\.\d+){1,3}\s*[^a-zA-Z].*$")  # 形如 图 5.2.1 xxx


def main():
    total = 0
    hit = 0
    empty_alt_examples = []
    for fn in sorted(os.listdir(DIR)):
        if not fn.endswith(".md"):
            continue
        with open(os.path.join(DIR, fn), encoding="utf-8") as f:
            lines = f.read().splitlines()
        for i, ln in enumerate(lines):
            if not IMG_RE.search(ln):
                continue
            total += 1
            # 向后找首个非空行
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and CAP_RE.match(lines[j].strip()):
                hit += 1
            elif len(empty_alt_examples) < 8:
                nxt = lines[j].strip()[:40] if j < len(lines) else "<EOF>"
                empty_alt_examples.append((fn, ln[:60], nxt))
    print(f"图片引用总数 {total}，图后紧跟题注行 {hit}（{hit/total*100:.1f}%）")
    print("未命中示例:")
    for fn, ref, nxt in empty_alt_examples:
        print(f"  [{fn}] {ref}")
        print(f"      紧随: {nxt!r}")


if __name__ == "__main__":
    main()
