# -*- coding: utf-8 -*-
"""录屏课件图片的快速诊断：按文件夹采样，测每个文件夹内的
黑/暗屏、重复帧、分辨率分布、窗口抖动。

只打印统计；不写任何文件。
"""
import collections
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
from PIL import Image, ImageOps

ROOT = r"D:\AAA_Courses\软件工程概论\软件工程课件"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def analyze_folder(folder):
    fpath = os.path.join(ROOT, folder)
    pages = sorted(f for f in os.listdir(fpath) if f.lower().endswith(".jpg"))
    if not pages:
        return folder, {"pages": 0}

    sizes = collections.Counter()
    brights = []            # 全图灰度均值
    contrasts = []          # 全图灰度标准差（内容复杂度）
    has_ppt_bg = []         # 是否有大面积浅色背景（典型 PPT 幻灯片特征）

    # 全量跑 numpy 版（~0.15s/张，811 张 ≈ 2 min）
    prev_arr = None
    diffs = []              # 与前一帧的 L1 距离（0..1）
    for pg in pages:
        p = os.path.join(fpath, pg)
        try:
            img = Image.open(p).convert("L")
        except Exception:
            continue
        w, h = img.size
        sizes[(w, h)] += 1
        arr = np.asarray(img, dtype=np.float32)
        brights.append(arr.mean() / 255.0)
        contrasts.append(arr.std() / 255.0)

        # PPT 幻灯片通常背景是浅灰/白色（>230 占比高），
        # 而黑屏（全暗）、网页（复杂多彩）、终端（深色满铺）在这个指标上会偏离。
        light_ratio = float((arr > 230).mean())
        dark_ratio = float((arr < 30).mean())
        has_ppt_bg.append(light_ratio > 0.35 and dark_ratio < 0.15)

        if prev_arr is not None:
            # 缩到 16x16 算 L1，足够检测重复 / 微抖动，速度快
            a = arr[::max(1, h // 16), ::max(1, w // 16)]
            b = prev_arr
            if a.shape == b.shape:
                diffs.append(float(np.abs(a - b).mean() / 255.0))
        prev_arr = arr[::max(1, h // 16), ::max(1, w // 16)]

    stats = {
        "pages": len(pages),
        "sizes": dict(sizes),
        "bright_mean": float(np.mean(brights)) if brights else 0,
        "bright_min": float(np.min(brights)) if brights else 0,
        "bright_max": float(np.max(brights)) if brights else 0,
        "dark_ratio_mean": float(np.mean(
            [float((np.asarray(Image.open(os.path.join(fpath, pg)).convert("L"))).mean() < 0.08)
             for pg in pages[:min(20, len(pages))]])) if False else 0,  # placeholder
        "ppt_bg_ratio": float(np.mean(has_ppt_bg)) if has_ppt_bg else 0,
        "diff_mean": float(np.mean(diffs)) if diffs else 0,
        "diff_p10": float(np.percentile(diffs, 10)) if diffs else 0,
        "diff_p90": float(np.percentile(diffs, 90)) if diffs else 0,
        "near_dup_count": sum(1 for d in diffs if d < 0.015),     # 阈值 ≈ 几乎相同
        "near_dup_ratio": sum(1 for d in diffs if d < 0.015) / max(1, len(diffs)),
        "all_pages": pages,   # 供异常定位
        "diffs": diffs,
        "brights": brights,
        "ppt_bg_flags": has_ppt_bg,
    }
    return folder, stats


def main():
    folders = sorted(d for d in os.listdir(ROOT)
                     if os.path.isdir(os.path.join(ROOT, d)))
    print(f"待诊断 {len(folders)} 个文件夹\n")

    results = {}
    with ProcessPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(analyze_folder, f): f for f in folders}
        for i, fut in enumerate(as_completed(futs), 1):
            folder, stats = fut.result()
            results[folder] = stats
            print(f"[{i}/{len(folders)}] {folder}")

    # 汇总
    print("=" * 80)
    print(f"{'文件夹':<40} {'页数':>5} {'近重复':>6} {'暗屏':>5} {'非PPT':>6} {'亮度均值':>8} {'diff均值':>9}")
    print("-" * 80)
    for folder in sorted(results):
        s = results[folder]
        if s["pages"] == 0:
            continue
        near_dup = s["near_dup_count"]
        # 暗屏 = 亮度均值 < 0.12
        dark = sum(1 for b in s["brights"] if b < 0.12)
        # 非 PPT = ppt_bg_ratio 低
        non_ppt = int((1 - s["ppt_bg_ratio"]) * s["pages"])
        print(f"{folder:<40} {s['pages']:>5} {near_dup:>6} {dark:>5} {non_ppt:>6} "
              f"{s['bright_mean']:>8.3f} {s['diff_mean']:>9.4f}")

    # 异常清单
    print("\n=== 异常定位（仅打印前 5 张）===")
    for folder in sorted(results):
        s = results[folder]
        if s["pages"] < 5:
            print(f"\n[{folder}] 页数极少 ({s['pages']})，疑似异常日：")
            for pg in s["all_pages"][:3]:
                print(f"   {pg}")

        # 连续重复段（≥ 3 帧 diff < 0.015）
        runs, cur = [], 0
        for d in s["diffs"]:
            if d < 0.015:
                cur += 1
            else:
                if cur >= 3:
                    runs.append(cur)
                cur = 0
        if cur >= 3:
            runs.append(cur)
        if runs:
            print(f"\n[{folder}] 连续重复段：{runs} 张（可能是老师没换页时录屏器一直在存）")

        # 暗屏段（亮度均值 < 0.12）
        dark_runs, cur = [], 0
        for b in s["brights"]:
            if b < 0.12:
                cur += 1
            else:
                if cur >= 2:
                    dark_runs.append(cur)
                cur = 0
        if cur >= 2:
            dark_runs.append(cur)
        if dark_runs:
            print(f"[{folder}] 暗屏段：{dark_runs} 张")

        # 分辨率异常（≠ 主分辨率）
        main_size = max(s["sizes"], key=s["sizes"].get) if s["sizes"] else None
        if main_size:
            anomalies = [(sz, cnt) for sz, cnt in s["sizes"].items()
                         if sz != main_size]
            if anomalies:
                print(f"[{folder}] 主分辨率 {main_size}，异常尺寸：{anomalies}")


if __name__ == "__main__":
    main()
