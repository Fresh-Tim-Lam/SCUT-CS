# -*- coding: utf-8 -*-
"""单页校验：打印某页的标题、插图与按 XY-cut 还原后的阅读顺序。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ocr_deps"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import fitz
import ppt_build as B

JOBS = [("Lecture1.pdf", 2), ("Lecture1.pdf", 8), ("Lecture1.pdf", 18),
        ("Lecture2.pdf", 22), ("Lecture5.pdf", 4), ("Lecture4.pdf", 15)]


def check(pdf, pno):
    doc = fitz.open(os.path.join(B.PPT_DIR, pdf))
    page = doc[pno - 1]
    W, H = page.rect.width, page.rect.height
    lines, rasters, vectors = B.collect(page)
    body, _ = B.strip_ui_lines(lines, W, H)

    band = [l for l in body if (l["bb"][1] + l["bb"][3]) / 2 < 0.22 * H]
    title = ""
    if band:
        head = max(band, key=lambda l: l["s"])
        title = head["t"] if head["s"] >= 13 else ""

    kept = B.classify_clusters(B.build_clusters(vectors, rasters, W, H), body, W, H)
    figs = sorted(kept, key=lambda c: (c["bb"][1], c["bb"][0]))

    fig_boxes = [c["bb"] for c in figs
                 if c["kind"] == "fig" and B.area(c["bb"]) / (W * H) < B.DROP_TEXT_AREA]
    kept_lines = []
    for l in body:
        if l is (max(band, key=lambda x: x["s"]) if band and max(band, key=lambda x: x["s"])["s"] >= 13 else None):
            continue
        cx, cy = (l["bb"][0] + l["bb"][2]) / 2, (l["bb"][1] + l["bb"][3]) / 2
        if any(b[0] - 1 <= cx <= b[2] + 1 and b[1] - 1 <= cy <= b[3] + 1 for b in fig_boxes):
            continue
        kept_lines.append(l)

    boxes = [{"bb": g["bb"], "type": "text", "g": g} for g in B.group_lines(kept_lines)]
    for i, c in enumerate(figs):
        if c["kind"] != "slide":
            boxes.append({"bb": c["bb"], "type": "fig", "c": c, "i": i + 1})

    lh = sorted(l["bb"][3] - l["bb"][1] for l in kept_lines)
    med_h = lh[len(lh) // 2] if lh else 10
    ordered = B.xy_cut(boxes, max(3.0, 0.4 * med_h), max(8.0, 0.03 * W))

    print(f"\n{'='*90}\n{pdf} p{pno}  {W:.0f}x{H:.0f}  标题=「{title}」")
    print(f"插图 {len(figs)} 个:")
    for i, c in enumerate(figs, 1):
        print(f"   f{i} {c['kind']:<5} area={B.area(c['bb'])/(W*H)*100:6.2f}% "
              f"bb=({c['bb'][0]:.0f},{c['bb'][1]:.0f})-({c['bb'][2]:.0f},{c['bb'][3]:.0f})")
    print("阅读顺序:")
    for b in ordered:
        y = f"y={b['bb'][1]:6.1f}"
        if b["type"] == "fig":
            print(f"   {y}  [图 f{b['i']}]")
        else:
            txt = B.render_paragraph(b["g"]).replace("\n", " / ")
            print(f"   {y}  {txt[:78]}")
    doc.close()


if __name__ == "__main__":
    for pdf, p in JOBS:
        check(pdf, p)
