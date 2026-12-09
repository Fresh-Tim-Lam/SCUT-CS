# -*- coding: utf-8 -*-
"""全库扫描：教材/*.md（含 .memoria/sidecars 不考虑）中图片引用 vs KB 根 .memoria/images 实存文件。"""
import os
import re
import sys

PAT = re.compile(r"!\[[^\]]*\]\(<?([^)>\s]+)>?\)")

ROOTS = [
    r"D:\AAA_Courses\数字通信原理",
    r"D:\AAA_Courses\现代操作系统",
    r"D:\AAA_Courses\计算机图形学",
    r"D:\AAA_Courses\计算机网路",
    r"D:\AAA_Courses\软件工程概论",
]


def scan(root):
    img_dir = os.path.join(root, ".memoria", "images")
    have = set(os.listdir(img_dir)) if os.path.isdir(img_dir) else set()
    md_files = []
    for dirpath, dirnames, filenames in os.walk(root):
        # 跳过隐藏目录与备份目录
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and not d.endswith("_old") and d != "__pycache__"]
        for fn in filenames:
            if fn.lower().endswith(".md"):
                md_files.append(os.path.join(dirpath, fn))
    refs = 0
    missing = []
    used = set()
    for p in md_files:
        with open(p, "r", encoding="utf-8") as f:
            for i, ln in enumerate(f, 1):
                for m in PAT.finditer(ln):
                    refs += 1
                    base = os.path.basename(m.group(1))
                    used.add(base)
                    if base not in have:
                        missing.append((os.path.relpath(p, root), i, base))
    return len(have), refs, missing, used


if __name__ == "__main__":
    for root in ROOTS:
        if not os.path.isdir(root):
            print(f"[SKIP] {root}")
            continue
        n_img, refs, missing, used = scan(root)
        orphan = len([x for x in os.listdir(os.path.join(root, ".memoria", "images")) if x not in used]) if n_img else 0
        print(f"{os.path.basename(root):10s} on_disk={n_img:4d} refs={refs:4d} missing={len(missing):4d} orphan={orphan:4d}")
        for rel, line, base in missing[:3]:
            print(f"    MISSING {rel} L{line} {base}")
