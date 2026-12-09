# -*- coding: utf-8 -*-
"""对比同一插图页范围（PDF 144-149）内 pipeline/vlm 的图片检测与裁切元数据。"""
import json
import re
import os

SCAN1_CL = r"D:\AAA_Courses\实验对比\scan1\数字通信原理\ocr\数字通信原理_content_list.json"
VLM_BASE = r"D:\AAA_Courses\实验对比\vlm_scan_144\数字通信原理\vlm"
HYB_BASE = r"D:\AAA_Courses\实验对比\hybrid_scan_144\数字通信原理\hybrid_auto"


def imgs_of(base):
    cl = json.load(open(os.path.join(base, "数字通信原理_content_list.json"), encoding="utf-8"))
    md = open(os.path.join(base, "数字通信原理.md"), encoding="utf-8").read()
    imgs = [x for x in cl if isinstance(x, dict) and x.get("type") == "image"]
    refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", md)
    imdir = os.path.join(base, "images")
    files = sorted(os.listdir(imdir)) if os.path.isdir(imdir) else []
    return imgs, refs, files


def show(tag, imgs, refs, files):
    print(f"== {tag}: content_list imgs={len(imgs)}, md refs={len(refs)}, images_dir={len(files)}")
    for im in imgs:
        print(f'   page{im.get("page_idx")}: {str(im.get("img_path"))[:36]} bbox={im.get("bbox")} cap={im.get("image_caption")}')


# pipeline：scan1 覆盖 abs 118-150，取 rel 27-32 即 abs 145-150 段的图
pcl = json.load(open(SCAN1_CL, encoding="utf-8"))
pimgs = [x for x in pcl if isinstance(x, dict) and x.get("type") == "image" and 26 <= x.get("page_idx", -1) <= 33]
pdir = os.path.join(r"D:\AAA_Courses\实验对比\scan1\数字通信原理\ocr", "images")
pfiles = sorted(os.listdir(pdir)) if os.path.isdir(pdir) else []
prefs = []
show("pipe(scan1 abs 145-150)", pimgs, prefs, pfiles)
print()
vimg, vref, vfiles = imgs_of(VLM_BASE)
show("vlm(abs 144-149)", vimg, vref, vfiles)
print()
if os.path.isdir(HYB_BASE):
    himg, href, hfiles = imgs_of(HYB_BASE)
    show("hybrid(abs 144-149)", himg, href, hfiles)
else:
    print("hybrid not ready yet")
