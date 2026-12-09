# -*- coding: utf-8 -*-
"""生成目检预览图：页面缩略图上叠加裁切框（红=插图 橙=公式/矩阵 蓝=整页幻灯图）。"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ocr_deps"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import fitz
from PIL import Image, ImageDraw

KB = r"D:\AAA_Courses\计算机图形学"
STAGE = r"D:\AAA_Courses\实验对比\图形学_ppt_stage"
OUT = os.path.join(STAGE, "preview")
ZOOM = 0.75
COLS = 6
PER_IMG = 36

COLORS = {"fig": (220, 30, 30), "formula": (240, 150, 0), "slide": (30, 90, 220)}


def thumb(pdf_path, page, detail):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), colorspace=fitz.csRGB)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    d = ImageDraw.Draw(img)
    for f in detail.get("figures", []):
        r = f["rect"]
        col = COLORS["slide"] if f["kind"] == "slide" else COLORS["fig"]
        d.rectangle([r[0] * ZOOM, r[1] * ZOOM, r[2] * ZOOM, r[3] * ZOOM], outline=col, width=2)
    for g in detail.get("grids", []):
        r = g["rect"]
        d.rectangle([r[0] * ZOOM, r[1] * ZOOM, r[2] * ZOOM, r[3] * ZOOM],
                    outline=COLORS["formula"], width=2)
    d.rectangle([0, 0, img.width - 1, img.height - 1], outline=(160, 160, 160), width=1)
    bar = Image.new("RGB", (img.width, 14), (245, 245, 245))
    ImageDraw.Draw(bar).text((3, 2), f"p{detail['page']}", fill=(0, 0, 0))
    out = Image.new("RGB", (img.width, img.height + 14), (255, 255, 255))
    out.paste(img, (0, 14))
    out.paste(bar, (0, 0))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(STAGE, "build_report.json"), encoding="utf-8") as f:
        report = json.load(f)

    for key, info in report.items():
        pages = info["pages_detail"]
        # 抽样：优先取有裁切框的页
        with_boxes = [p for p in pages if p["figures"] or p.get("grids")]
        rest = [p for p in pages if not (p["figures"] or p.get("grids"))]
        sample = with_boxes[:PER_IMG]
        if len(sample) < PER_IMG:
            step = max(1, len(rest) // (PER_IMG - len(sample)))
            sample += rest[::step][:PER_IMG - len(sample)]
        sample.sort(key=lambda p: p["page"])

        doc = fitz.open(os.path.join(KB, "ppt", info["file"]))
        tiles = [thumb(os.path.join(KB, "ppt", info["file"]), doc[p["page"] - 1], p)
                 for p in sample]
        doc.close()
        if not tiles:
            continue
        w, h = tiles[0].size
        rows = (len(tiles) + COLS - 1) // COLS
        sheet = Image.new("RGB", (w * COLS, h * rows), (255, 255, 255))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % COLS) * w, (i // COLS) * h))
        path = os.path.join(OUT, f"{key}_preview.png")
        sheet.save(path)
        print(f"[{key}] {info['file']}  抽样 {len(tiles)} 页 -> {path}")


if __name__ == "__main__":
    main()
