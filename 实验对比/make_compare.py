# -*- coding: utf-8 -*-
"""按 md 插图顺序将 pipeline 与 vlm 的裁切图合成并排对比图。"""
import os
import re
from PIL import Image, ImageDraw, ImageOps

PIPE_MD = r"D:\AAA_Courses\实验对比\pipeline_seg2\数字通信原理\ocr\数字通信原理.md"
PIPE_IMG = r"D:\AAA_Courses\实验对比\pipeline_seg2\数字通信原理\ocr\images"
VLM_MD = r"D:\AAA_Courses\实验对比\vlm_seg2\数字通信原理\vlm\数字通信原理.md"
VLM_IMG = r"D:\AAA_Courses\实验对比\vlm_seg2\数字通信原理\vlm\images"
OUT = r"D:\AAA_Courses\实验对比\图片对比"

os.makedirs(OUT, exist_ok=True)


def img_order(md_path, img_dir):
    order = []
    with open(md_path, encoding="utf-8") as f:
        for line in f:
            for m in re.finditer(r"!\[[^\]]*\]\((?:\./)?(?:ocr/)?images/([^)\s]+)\)", line):
                order.append(m.group(1))
    return order


def load_resized(path, h=320):
    im = Image.open(path).convert("RGB")
    w = int(im.width * h / im.height)
    return im.resize((w, h), Image.LANCZOS)


pipe_order = img_order(PIPE_MD, PIPE_IMG)
vlm_order = img_order(VLM_MD, VLM_IMG)
print(f"pipeline 引用顺序 {len(pipe_order)} 张, vlm 引用顺序 {len(vlm_order)} 张")

pairs = []
for i, name in enumerate(pipe_order):
    vlm_name = vlm_order[i] if i < len(vlm_order) else None
    p1 = os.path.join(PIPE_IMG, name)
    p2 = os.path.join(VLM_IMG, vlm_name) if vlm_name and os.path.exists(os.path.join(VLM_IMG, vlm_name)) else None
    pairs.append((i + 1, p1, p2, name, vlm_name))

canvas_h = 340
canvas_w = 0
item_rects = []
for i, p1, p2, n1, n2 in pairs:
    im1 = load_resized(p1)
    w = im1.width
    w2 = im2.width if (p2 and (im2 := load_resized(p2))) else 0
    total = w + w2 + 8 + (0 if p2 else 200)
    canvas_w = max(canvas_w, total)
    item_rects.append((i, p1, p2, im1.width, im2.width if p2 else 0, n1, n2))

print(f"共 {len(pairs)} 对")
for i, p1, p2, n1, n2 in pairs[:5]:
    print(f"  #{i}: pipeline={n1[:16]}... vlm={n2[:16] if n2 else None}")

# 保存拼接图
for i, p1, p2, n1, n2 in pairs:
    im1 = load_resized(p1)
    if p2:
        im2 = load_resized(p2)
        gap = 8
        w = im1.width + gap + im2.width
        canvas = Image.new("RGB", (w, im1.height), (255, 255, 255))
        canvas.paste(im1, (0, 0))
        canvas.paste(im2, (im1.width + gap, 0))
        draw = ImageDraw.Draw(canvas)
        draw.line([(im1.width + gap // 2, 0), (im1.width + gap // 2, im1.height)], fill=(255, 0, 0), width=2)
        canvas.save(os.path.join(OUT, f"{i:02d}_pipe_vs_vlm.png"))
    else:
        # 无对照：仅存 pipeline 侧（右侧留白）
        im1 = load_resized(p1)
        canvas = Image.new("RGB", (im1.width + 200, im1.height), (255, 255, 255))
        canvas.paste(im1, (0, 0))
        canvas.save(os.path.join(OUT, f"{i:02d}_pipe_only.png"))
print(f"对比图已保存到 {OUT}")
