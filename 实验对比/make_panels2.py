# -*- coding: utf-8 -*-
"""按 md 引用顺序做"同一插图"的三引擎裁切并排对比 + 像素相似度验证。
结论依据：三引擎 md 图片引用顺序一致、逐张尺寸几乎相同。"""
import os
from PIL import Image, ImageDraw
import numpy as np

OUT = r"D:\AAA_Courses\实验对比\图片对比\panels"
os.makedirs(OUT, exist_ok=True)
PIPE_IMG = r"D:\AAA_Courses\实验对比\pipeline_scan_144\数字通信原理\ocr\images"
VLM_IMG = r"D:\AAA_Courses\实验对比\vlm_scan_144\数字通信原理\vlm\images"
HYB_IMG = r"D:\AAA_Courses\实验对比\hybrid_scan_144\数字通信原理\hybrid_auto\images"

# 按 md 引用顺序的哈希前缀（pipeline / vlm；hybrid 与 vlm 同 hash）
PAIRS = [
    ("5423bddaa59b62ba619e3677c4c4e", "c40aa0180a6b08bf444e767783b4a2e7"),
    ("4768cf707a6c68b27a31771232b4c", "e3427c140e8d9d0da4d2fe614fba448d0"),
    ("8f26ca2cb2ef1b46e03b2143bee20ed", "043adef95fa29246911b6dc13fdc64658"),
    ("28be2040ff3689aa3de190267007f1f4", "4ce20614ae13a6484898c0a8a3f92225"),
]
ROWS = [  # (显示名, images 目录, 前缀, 标签色)
    ("A pipeline", PIPE_IMG, 0, (180, 40, 40)),
    ("B vlm-engine", VLM_IMG, 1, (40, 90, 180)),
    ("C hybrid-engine", HYB_IMG, 1, (40, 130, 60)),
]


def find(img_dir, prefix):
    for f in os.listdir(img_dir):
        if f.startswith(prefix):
            return os.path.join(img_dir, f)
    return None


def arr(path):
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)


def sim(a, b):
    """同高同宽缩放后逐像素相似度：返回 (归一化MSE, 相关系数)。MSE 0=完全一致。"""
    h = 240
    ia = a.resize((max(1, int(a.width * h / a.height)), h), Image.LANCZOS)
    ib = b.resize((max(1, int(b.width * h / b.height)), h), Image.LANCZOS)
    w = min(ia.width, ib.width)
    ia = ia.resize((w, h), Image.LANCZOS)
    ib = ib.resize((w, h), Image.LANCZOS)
    aa = np.asarray(ia, dtype=np.float32)
    bb = np.asarray(ib, dtype=np.float32)
    mse = float(((aa - bb) ** 2).mean()) / (255.0 ** 2)
    cc = np.corrcoef(aa.ravel(), bb.ravel())[0, 1]
    return mse, cc


def thumb(im, target_h=300):
    w = max(1, int(im.width * target_h / im.height))
    return im.resize((w, target_h), Image.LANCZOS)


print("同插图配对相似度（缩放对齐后）:")
ROW_H = 300
cols = []
for i, (pp, vp) in enumerate(PAIRS, 1):
    pipe_path = find(PIPE_IMG, pp)
    vlm_path = find(VLM_IMG, vp)
    hyb_path = find(HYB_IMG, vp)
    pipe_im = Image.open(pipe_path)
    vlm_im = Image.open(vlm_path)
    hyb_im = Image.open(hyb_path)
    mse, cc = sim(pipe_im, vlm_im)
    print(f"  插图#{i}: pipe={pipe_im.size} vlm={vlm_im.size} hyb={hyb_im.size} | MSE={mse:.4f} corr={cc:.4f}")
    # 行序列: 名称 + 图
    rows = []
    for rname, _dir, pi, color in ROWS:
        im = [pipe_im, vlm_im, hyb_im][ROWS.index((rname, _dir, pi, color))]
        rows.append((rname, im, color))
    # 计算各行的缩略图
    thumbs = [(nm, thumb(im, ROW_H), col) for nm, im, col in rows]
    col_w = max(t.width for _, t, _ in thumbs) + 10
    label_h = 30
    block_h = label_h * 3 + ROW_H * 3
    canvas = Image.new("RGB", (col_w, block_h), (245, 245, 245))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, col_w, 30], fill=(30, 60, 120))
    d.text((6, 6), f"插图#{i}", fill=(255, 255, 255))
    d.text((col_w - 210, 6), f"pipe {pipe_im.size[0]}x{pipe_im.size[1]}", fill=(255, 255, 255))
    y = 30
    for nm, t, color in thumbs:
        d.text((4, y + 4), nm, fill=color)
        canvas.paste(t, ((col_w - t.width) // 2, y + label_h))
        y += label_h + ROW_H
    cols.append(canvas)

gap = 12
total_w = sum(c.width for c in cols) + gap * (len(cols) - 1)
total_h = max(c.height for c in cols)
sheet = Image.new("RGB", (total_w, total_h), (255, 255, 255))
x = 0
for c in cols:
    sheet.paste(c, (x, 0))
    x += c.width + gap
outp = os.path.join(OUT, "同插图并排_ABC.png")
sheet.save(outp)
print("saved", outp, sheet.size)
