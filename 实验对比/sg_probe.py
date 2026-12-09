# -*- coding: utf-8 -*-
"""抽样看几个误判样本的精确指标，给规则调参用。"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\AAA_Courses\实验对比")
from sg_classify import classify

SAMPLES = [
    # 11 那两张（深色 PPT 被误判 recorder_ui）
    r"D:\AAA_Courses\软件工程概论\软件工程课件\11_2026-11-10第5-7节\page_051.jpg",
    r"D:\AAA_Courses\软件工程概论\软件工程课件\11_2026-11-10第5-7节\page_053.jpg",
    # 再看一张真正的 recorder_ui 对比
    r"D:\AAA_Courses\软件工程概论\软件工程课件\04_2026-09-20第5-7节\page_001.jpg",
    r"D:\AAA_Courses\软件工程概论\软件工程课件\04_2026-09-20第5-7节\page_074.jpg",
    # 13 的 Edge PDF (UML)
    r"D:\AAA_Courses\软件工程概论\软件工程课件\13_2026-11-24第5-7节\page_062.jpg",
    r"D:\AAA_Courses\软件工程概论\软件工程课件\13_2026-11-24第5-7节\page_075.jpg",
    # 13 的桌面截图
    r"D:\AAA_Courses\软件工程概论\软件工程课件\13_2026-11-24第5-7节\page_099.jpg",
]

print(f"{'文件':<60} {'分类':<14} {'bright_all':>10} {'bright_center':>14} {'bright_edge':>12} {'gap':>8} {'contrast':>9} {'thumb':>6} {'reason':<30}")
print("-" * 175)
for p in SAMPLES:
    if not os.path.exists(p):
        print(f"{os.path.basename(p):<60} [不存在]")
        continue
    lbl, m = classify(p)
    fn = os.path.join(os.path.basename(os.path.dirname(p)), os.path.basename(p))
    print(f"{fn:<60} {lbl:<14} {m['bright_all']:>10.3f} {m['bright_center']:>14.3f} "
          f"{m['bright_edge']:>12.3f} {m['edge_center_gap']:>8.3f} {m['contrast_center']:>9.3f} "
          f"{str(m['has_left_thumb']):>6} {m.get('reason','')}")
