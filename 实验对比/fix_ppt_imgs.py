# -*- coding: utf-8 -*-
"""为纯图片行前后补空行（确保 image-block 独立且与邻块有间距）。"""
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

IMG_ONLY = re.compile(r"^\s*!\[[^\]]*\]\([^)]*\)\s*$")
for name in sys.argv[1:]:
    p = os.path.join(r"D:\AAA_Courses\数字通信原理\img", name)
    lines = open(p, encoding="utf-8").read().splitlines()
    out = []
    n = 0
    for i, ln in enumerate(lines):
        is_img = IMG_ONLY.match(ln)
        if is_img and out and out[-1].strip():
            out.append("")  # 与上一行补空行
            n += 1
        out.append(ln)
        # 查看下一原始行是否非空非图片行，若是则紧跟补空行（保持图片独立块）
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if is_img and nxt.strip() and not IMG_ONLY.match(nxt):
            out.append("")
            n += 1
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    open(p, "w", encoding="utf-8").write(text)
    print(f"{name}: 补空行 {n} 处")
