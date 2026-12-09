# -*- coding: utf-8 -*-
"""图题绑定：对 教材_new/*.md 中 alt 为空的图片引用自动填充题注。
- A: 图片后首个非空行(跳过空行与 <details> 块)为 '图N ...' 题注行 → 填 alt
- B: 图片前一行是题注行 → 填 alt（仅当 A 不中）
其余(图前 6 行/无题注)留空。
"""
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DIR = sys.argv[1] if len(sys.argv) > 1 else r"D:\AAA_Courses\实验对比\数通_hybrid_full\教材_new"
IMG_REF = re.compile(r"!\[([^\]]*)\]\(\.memoria/images/[^)]+\)")
CAP_RE = re.compile(r"^图\s*\d+(?:[.\-]\d+){1,3}\s+.{1,80}$")


def next_nonempty_skip_details(lines, i):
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
    total = bound = 0
    for fn in sorted(os.listdir(DIR)):
        if not fn.endswith(".md"):
            continue
        path = os.path.join(DIR, fn)
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        changed = 0
        for i, ln in enumerate(lines):
            if not IMG_REF.search(ln) or IMG_REF.search(ln).group(1):
                continue  # 无引用或已有 alt
            cap = None
            j = next_nonempty_skip_details(lines, i)
            if j is not None and CAP_RE.match(lines[j].strip()):
                cap = lines[j].strip()
            else:
                p = prev_nonempty(lines, i)
                if p is not None and CAP_RE.match(lines[p].strip()):
                    cap = lines[p].strip()
            total += 1
            if cap:
                cap = re.sub(r"[\[\]]", "", cap).replace("|", "\\|")
                m = IMG_REF.search(ln)
                old = m.group(0)              # ![](url)
                url_part = old.split("(", 1)[1]  # url)
                lines[i] = ln.replace(old, f"![{cap}]({url_part}")
                bound += 1
                changed += 1
        if changed:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            print(f"{fn}: 填充 {changed}")
    print(f"统计: 引用(空alt) {total}，成功绑定 {bound} ({bound/total*100:.1f}%)")


if __name__ == "__main__":
    main()
