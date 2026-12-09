# -*- coding: utf-8 -*-
"""检查三引擎对 144-149 页插图的题注('图 xxxx')识别表现。"""
import re
import json
import os

PIPE_BASE = r"D:\AAA_Courses\实验对比\pipeline_scan_144\数字通信原理\ocr"
VLM_BASE = r"D:\AAA_Courses\实验对比\vlm_scan_144\数字通信原理\vlm"
HYB_BASE = r"D:\AAA_Courses\实验对比\hybrid_scan_144\数字通信原理\hybrid_auto"

print("== 1) pipeline content_list 的 image_caption 字段:")
cl = json.load(open(os.path.join(PIPE_BASE, "数字通信原理_content_list.json"), encoding="utf-8"))
for x in cl:
    if isinstance(x, dict) and x.get("type") == "image":
        print(f'   {str(x.get("img_path"))[:12]} page{144+x.get("page_idx")} cap={x.get("image_caption")}')

print()
print("== 2) 每张 md 插图引用前后文字中的'图N'线索:")
for tag, base in [("pipeline", PIPE_BASE), ("vlm", VLM_BASE), ("hybrid", HYB_BASE)]:
    md = open(os.path.join(base, "数字通信原理.md"), encoding="utf-8").read()
    print(f"--- {tag}")
    for m in re.finditer(r"!\[[^\]]*\]\([^)]+\)", md):
        pre = md[max(0, m.start() - 300):m.start()]
        post = md[m.end():m.end() + 150]
        # 找 pre+post 中 '图 ' '图4' '图N' 等题注线索
        clues = []
        for seg, nm in ((pre, "pre"), (post, "post")):
            for c in re.findall(r"图\s*\d+(?:\.\d+)?[^\n。；;]{0,28}", seg):
                clues.append(f"{nm}:{c.strip()[:30]}")
        fname = os.path.basename(m.group(0).split("(")[1].split(")")[0])
        print(f"   ref {fname[:12]} | 邻近题注线索: {clues[:4]}")
