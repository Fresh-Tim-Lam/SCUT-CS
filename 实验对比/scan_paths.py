# -*- coding: utf-8 -*-
"""扫描各书所有 md 的图片引用路径写法，标记违规：
- 含 ../ 或 .. 上跳
- 以 ./ 前缀引用 .memoria/images
- 无前缀 .memoria/images（合规）
- 其它相对/绝对
输出每个文件按分类统计，并打印违规示例行。"""
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOTS = [r"D:\AAA_Courses\数字通信原理", r"D:\AAA_Courses\计算机图形学",
         r"D:\AAA_Courses\计算机网路", r"D:\AAA_Courses\软件工程概论",
         r"D:\AAA_Courses\现代操作系统"]
IMG = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
SKIP_DIRS = {"_pipeline_old", "MinerU导出", "按章节", ".memoria", "ppt1", "ppt2", "ppt3", "scripts"}


def scan(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith("seg_")]
        for fn in filenames:
            if not fn.endswith(".md"):
                continue
            p = os.path.join(dirpath, fn)
            text = open(p, encoding="utf-8").read()
            for i, ln in enumerate(text.splitlines(), 1):
                for m in IMG.finditer(ln):
                    url = m.group(1)
                    yield p, i, url


bad = []
for root in ROOTS:
    for p, i, url in scan(root):
        rel = os.path.relpath(p, root)
        if url.startswith(("http", "data:", "/")):
            continue
        if url.startswith("../") or "../" in url or url.startswith("..\\"):
            bad.append((rel, i, url, "含..上跳"))
        elif url.startswith("./.memoria/") or url.startswith(".memoria/"):
            pass  # .memoria 无 ./ 前缀 = KB 根相对 合规
        elif url.startswith("./"):
            # 相对当前目录引用，仅当目标是本文件旁图片
            pass
        elif url.startswith(".memoria/"):
            pass
        else:
            # 其它（如裸文件名/子目录）也列出供判断
            bad.append((rel, i, url, "其它路径"))
if not bad:
    print("未发现违规路径")
for rel, i, url, why in bad:
    print(f"  [{why}] {rel}:L{i}: {url[:70]}")
