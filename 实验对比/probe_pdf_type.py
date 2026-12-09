# -*- coding: utf-8 -*-
"""判定 PDF 类型：逐页统计文字层字符数 + 满幅图片占比，输出文字版/图像版结论。"""
import os
import sys

import fitz

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def probe(pdf, sample=8):
    d = fitz.open(pdf)
    n = d.page_count
    step = max(1, n // sample)
    print(f"\n=== {os.path.basename(pdf)}  共 {n} 页 ===")
    print(f"{'页':>5}{'字符':>7}{'图片数':>7}{'最大图占页比':>13}  首页文字样例")
    tot_chars, img_only = 0, 0
    for i in range(0, n, step):
        pg = d[i]
        t = pg.get_text().strip()
        imgs = pg.get_images(full=True)
        page_area = pg.rect.width * pg.rect.height or 1
        cover = 0.0
        for im in imgs:
            for r in pg.get_image_rects(im[0]):
                cover = max(cover, (r.width * r.height) / page_area)
        if len(t) < 20 and cover > 0.8:
            img_only += 1
        tot_chars += len(t)
        print(f"{i + 1:>5}{len(t):>7}{len(imgs):>7}{cover * 100:>12.1f}%  {t[:34].replace(chr(10), ' / ')}")
    sampled = len(range(0, n, step))
    print(f"  抽样 {sampled} 页：平均 {tot_chars / sampled:.0f} 字符/页；"
          f"「图占比>80% 且文字<20」的页 {img_only}/{sampled}")
    print(f"  结论：{'图像版（走 hybrid-engine）' if img_only > sampled * 0.6 else '文字版（走 content_list 重建）'}")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        probe(p)
