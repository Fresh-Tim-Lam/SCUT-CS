# -*- coding: utf-8 -*-
"""把 img/ppt*.md 中非法路径 ../.memoria/images/ 修正为 .memoria/images/
（无前缀=相对知识库根，与文件深度无关，符合新规范）。"""
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

IMG = os.path.join(r"D:\AAA_Courses\数字通信原理\img")
for name in ["ppt1.md", "ppt2.md"]:
    p = os.path.join(IMG, name)
    text = open(p, encoding="utf-8").read()
    n = text.count("../.memoria/images/")
    text = text.replace("../.memoria/images/", ".memoria/images/")
    open(p, "w", encoding="utf-8").write(text)
    print(f"{name}: 修正 {n} 处")
