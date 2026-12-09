# -*- coding: utf-8 -*-
"""对比同一页范围（abs 144-149）内 pipeline/vlm/hybrid 的图片与引用，页码已换算为绝对页。"""
import json
import re
import os

PIPE_BASE = r"D:\AAA_Courses\实验对比\pipeline_scan_144\数字通信原理\ocr"
VLM_BASE = r"D:\AAA_Courses\实验对比\vlm_scan_144\数字通信原理\vlm"
HYB_BASE = r"D:\AAA_Courses\实验对比\hybrid_scan_144\数字通信原理\hybrid_auto"
START = 144  # 三批次的绝对起始页


def load(base, tag):
    cl = json.load(open(os.path.join(base, "数字通信原理_content_list.json"), encoding="utf-8"))
    md = open(os.path.join(base, "数字通信原理.md"), encoding="utf-8").read()
    imgs = [x for x in cl if isinstance(x, dict) and x.get("type") == "image"]
    refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", md)
    imdir = os.path.join(base, "images")
    files = sorted(os.listdir(imdir)) if os.path.isdir(imdir) else []
    print(f"== {tag} (abs {START}-{START+5}): content_list imgs={len(imgs)}, md refs={len(refs)}, images_dir={len(files)}")
    for im in imgs:
        abspg = START + im.get("page_idx", -1)
        print(f'   abs page{abspg}: {str(im.get("img_path"))[:36]} bbox={im.get("bbox")} cap={im.get("image_caption")}')
    # 列出 md 引用的文件（去重），附带其在 images 目录实际尺寸
    seen = set()
    for r in refs:
        name = os.path.basename(r)
        if name in seen:
            continue
        seen.add(name)
        fp = os.path.join(imdir, name)
        size = ""
        if os.path.exists(fp):
            from PIL import Image
            size = str(Image.open(fp).size)
        print(f'   md-ref {name[:36]} {size}')
    return imgs, refs, files


load(PIPE_BASE, "pipeline")
print()
load(VLM_BASE, "vlm")
print()
if os.path.isdir(HYB_BASE):
    load(HYB_BASE, "hybrid")
else:
    print("hybrid missing")
