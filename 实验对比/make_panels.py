# -*- coding: utf-8 -*-
"""生成插图裁切对比面板：原页区域(GT) vs pipeline vs vlm。
输出到 图片对比/panels/"""
import os
from PIL import Image, ImageDraw

OUT = r"D:\AAA_Courses\实验对比\图片对比\panels"
os.makedirs(OUT, exist_ok=True)

PIPE_IMG = r"D:\AAA_Courses\实验对比\pipeline_scan_144\数字通信原理\ocr\images"
VLM_IMG = r"D:\AAA_Courses\实验对比\vlm_scan_144\数字通信原理\vlm\images"
PAGE_DIR = r"D:\AAA_Courses\实验对比\原页"


def fullname(img_dir, prefix):
    for f in os.listdir(img_dir):
        if f.startswith(prefix):
            return os.path.join(img_dir, f)
    return None


def crop_page(page_png, box_xyxy_scaled2):
    """box 为原 PDF 单位(1600x2263)，scale=2 渲染后像素为 *2。"""
    im = Image.open(page_png)
    return im.crop(box_xyxy_scaled2)


def thumb(im, target_h=320):
    w = max(1, int(im.width * target_h / im.height))
    return im.resize((w, target_h), Image.LANCZOS)


def make_panel(name, title, ims, target_h=320):
    """ims: list of (label, PIL.Image 或 None)"""
    items = []
    for label, im in ims:
        if im is None:
            continue
        t = thumb(im, target_h)
        # 顶部加标签
        pad = 22
        canvas_w = t.width
        canvas = Image.new("RGB", (canvas_w, t.height + pad), (250, 250, 250))
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, canvas_w, pad], fill=(40, 40, 40))
        d.text((4, 4), label, fill=(255, 255, 255))
        canvas.paste(t, (0, pad))
        items.append(canvas)
    gap = 10
    total_w = sum(i.width for i in items) + gap * (len(items) - 1)
    total_h = max(i.height for i in items)
    canvas = Image.new("RGB", (total_w, total_h), (255, 255, 255))
    x = 0
    for i in items:
        canvas.paste(i, (x, 0))
        x += i.width + gap
    canvas.save(os.path.join(OUT, name))
    print("saved", os.path.join(OUT, name), canvas.size)
    return canvas


# ---- 组 A：页145 右侧曲线区域（图4.4.2 / 4.4.3）----
gt_a = crop_page(os.path.join(PAGE_DIR, "page145.png"), (962, 738, 1716, 1272))
p_a = fullname(PIPE_IMG, "4768cf707a6c68b27a31771232b4c")
v_a1 = fullname(VLM_IMG, "c40aa0180a6b08bf444e767783b4a2e7")
v_a2 = fullname(VLM_IMG, "e3427c140e8d9d0da4d2fe614fba448d0")
make_panel(
    "A_页145曲线区域_same.png",
    "页145 曲线区 (图4.4.2/4.4.3)",
    [("GT 原页区域", gt_a),
     ("pipeline 4768cf", Image.open(p_a) if p_a else None),
     ("vlm c40aa0", Image.open(v_a1) if v_a1 else None),
     ("vlm e3427c", Image.open(v_a2) if v_a2 else None)],
)

# ---- 组 B：页145 左侧插图区域 ----
gt_b = crop_page(os.path.join(PAGE_DIR, "page145.png"), (184, 778, 776, 1270))
p_b = fullname(PIPE_IMG, "5423bddaa59b62ba619e3677c4c4e")
make_panel(
    "B_页145左图_same.png",
    "页145 左侧插图",
    [("GT 原页区域", gt_b),
     ("pipeline 5423bd", Image.open(p_b) if p_b else None)],
)

# ---- 组 C：页148 图4.5.1 编码译码模型框图 ----
gt_c = crop_page(os.path.join(PAGE_DIR, "page148.png"), (556, 694, 1458, 758))
p_c = fullname(PIPE_IMG, "28be2040ff3689aa3de190267007f")
v_c = fullname(VLM_IMG, "4ce20614ae13a6484898c0a8a3f92")
make_panel(
    "C_页148框图_same.png",
    "页148 图4.5.1 编码和译码模型",
    [("GT 原页区域", gt_c),
     ("pipeline 28be20", Image.open(p_c) if p_c else None),
     ("vlm 4ce206", Image.open(v_c) if v_c else None)],
    target_h=160,
)
