# -*- coding: utf-8 -*-
"""诊断：逐页打印候选簇与判定原因，定位漏图。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ocr_deps"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import fitz
import ppt_build as B

TARGETS = [
    ("Lecture2.pdf", [11, 12, 22, 26, 3]),
    ("Lecture1.pdf", [18, 5]),
]


def diag(pdf, pno):
    doc = fitz.open(os.path.join(B.PPT_DIR, pdf))
    page = doc[pno - 1]
    W, H = page.rect.width, page.rect.height
    lines, rasters, vectors = B.collect(page)
    body, _ = B.strip_ui_lines(lines, W, H)
    clusters = B.build_clusters(vectors, rasters, W, H)
    kept = B.classify_clusters(clusters, body, W, H)
    print(f"\n=== {pdf} p{pno}  {W:.0f}x{H:.0f}  行={len(body)} "
          f"矢量={len(vectors)} 位图={len(rasters)} 簇={len(clusters)} 保留={len(kept)} ===")
    for c in sorted(clusters, key=lambda c: -B.area(c["bb"])):
        a = B.area(c["bb"]) / (W * H)
        txt = sum(min(B.inter_area(c["bb"], l["bb"]), B.area(l["bb"])) for l in body)
        tr = min(1.0, txt / B.area(c["bb"])) if B.area(c["bb"]) else 0
        verdict = "KEEP" if c in kept else ("skip:ras" if c["ras_area"] / (W * H) < 0.005
                                           else ("skip:items" if c["vec_items"] < B.MIN_VEC_ITEMS
                                                 else ("skip:txt" if tr >= B.TXT_OVERLAP_VEC else "skip:area")))
        print(f"   {verdict:<10} area={a*100:6.2f}% vec_items={c['vec_items']:<4} "
              f"ras={c['ras_area']/(W*H)*100:5.2f}% txt={tr*100:5.1f}% "
              f"bb=({c['bb'][0]:.0f},{c['bb'][1]:.0f})-({c['bb'][2]:.0f},{c['bb'][3]:.0f})")
    doc.close()


if __name__ == "__main__":
    for pdf, pages in TARGETS:
        for p in pages:
            diag(pdf, p)
