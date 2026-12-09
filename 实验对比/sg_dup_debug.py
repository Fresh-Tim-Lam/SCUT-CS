# -*- coding: utf-8 -*-
"""分析 duplicate 误判：打印每个被标 duplicate 的图片的实际 diff 值、
前后帧的分类标签，帮看清阈值应该调到多少。"""
import json
import os
import sys

sys.path.insert(0, r"D:\AAA_Courses\实验对比")

SRC_ROOT = r"D:\AAA_Courses\软件工程概论\软件工程课件"
MANIFEST = r"D:\AAA_Courses\软件工程概论\软件工程课件_discarded\_discard_manifest.json"

DUP = {"duplicate_of_prev"}

with open(MANIFEST, encoding="utf-8") as f:
    mf = json.load(f)

print(f"manifest 共 {mf['total']} 张丢弃；其中 duplicate = {sum(1 for it in mf['items'] if it['label_after'] in DUP)}")

# 分组打印：dup 条目按 diff_prev 排序
items = [it for it in mf["items"] if it["label_after"] in DUP]
items.sort(key=lambda it: it["diff_prev"] or 0)

print("\n=== duplicate_of_prev 的 diff_prev 分布（按值升序）===")
print(f"{'diff_prev':>10}  {'文件夹':<40}  文件")
print("-" * 90)
for it in items:
    print(f"{(it['diff_prev'] or 0):>10.5f}  {it['folder']:<40}  {it['file']}")

# 同时看：如果阈值从 0.015 改成 0.005、0.008、0.020，各能救回多少
print("\n=== 阈值扫描：多少 duplicate 其实 diff 远高于阈值？===")
for t in [0.005, 0.008, 0.010, 0.012, 0.015, 0.020, 0.025]:
    n = sum(1 for it in items if (it["diff_prev"] or 0) > t)
    print(f"  阈值 0.015 改成 {t:.3f}  → 救回 {n}/{len(items)} 张 duplicate")

# 关键观察：同一幻灯片但光标不同位置，diff 会是多少？
# 采样：打印 diff 最高的 10 张 duplicate（最像"真·不同帧"）
print("\n=== diff 最高的 10 张 duplicate（最可能是误判）===")
for it in items[-10:]:
    print(f"  diff={it['diff_prev']:.4f}  {it['folder']}/{it['file']}  "
          f"bright_center={it['bright_center']:.3f}  gap={it['edge_center_gap']:.3f}")
