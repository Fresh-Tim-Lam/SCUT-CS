# -*- coding: utf-8 -*-
"""
软件工程概论录屏课件图片清洗诊断。
给每张图片打标签：
  ppt_show       - 幻灯片放映模式（全屏，最干净）    [保留]
  ppt_edit       - PowerPoint 编辑模式（左侧缩略图栏） [保留]
  ppt_blank      - 空白 PPT 编辑界面（无内容幻灯片）   [丢弃]
  recorder_ui    - 录屏器软件自身界面                 [丢弃]
  other_window   - 其它软件窗口（浏览器/编辑器/播放器） [丢弃]
  dark_screen    - 黑屏/待机                         [丢弃]

只打印统计 + 异常清单；不写任何文件、不移动原图。
"""
import collections
import os
import sys

import numpy as np
from PIL import Image

ROOT = r"D:\AAA_Courses\软件工程概论\软件工程课件"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def classify(img_path):
    """返回 (label, meta_dict)。meta 含调试指标。"""
    img = Image.open(img_path).convert("L")
    w, h = img.size
    arr = np.asarray(img, dtype=np.float32) / 255.0

    # 切区域：边缘 10% 用来测黑色屏幕边框、中间 60% 是幻灯片内容
    m = 0.10
    x1, x2 = int(w * m), int(w * (1 - m))
    y1, y2 = int(h * m), int(h * (1 - m))
    center = arr[y1:y2, x1:x2]
    edge_v = np.concatenate([arr[:, :x1].ravel(), arr[:, x2:].ravel(),
                             arr[:y1, :].ravel(), arr[y2:, :].ravel()])

    bright_all = float(arr.mean())
    bright_center = float(center.mean())
    bright_edge = float(edge_v.mean())
    contrast_center = float(center.std())
    edge_center_gap = bright_center - bright_edge

    # 左边缘 12% 窄条（检测编辑模式的缩略图栏）
    left_strip = arr[:, :int(w * 0.12)]
    bright_left = float(left_strip.mean())
    contrast_left = float(left_strip.std())
    # 缩略图栏：亮度 0.25–0.85 且对比度 > 0.04
    # （从深灰底到浅灰底的 PowerPoint 主题都覆盖）
    has_left_thumb = (0.25 < bright_left < 0.85) and contrast_left > 0.04

    meta = {
        "bright_all": bright_all, "bright_center": bright_center,
        "bright_edge": bright_edge, "edge_center_gap": edge_center_gap,
        "contrast_center": contrast_center, "has_left_thumb": has_left_thumb,
    }

    # --- 规则链（顺序敏感）---
    if bright_all < 0.08:
        meta["reason"] = "bright_all<0.08"
        return "dark_screen", meta

    # 录屏器深色 UI：整体暗 + 边缘中心没差 + **中间低对比**（整屏同色按钮/菜单）
    # 深色 PPT（深蓝底+白字）bright 也低，但 contrast_center ≥ 0.25 → 排除
    if (bright_all < 0.40 and edge_center_gap < 0.10
            and contrast_center < 0.20):
        meta["reason"] = "dark UI, low contrast"
        return "recorder_ui", meta

    # 深色 PPT 幻灯片：整体偏暗 + 边缘没差 + 但 center 高对比（白/黄字+图）
    if bright_all < 0.45 and contrast_center > 0.25:
        meta["reason"] = "dark slide (high contrast)"
        return "ppt_show", meta

    # Edge 浏览器 PDF（UML 教材）：白纸极亮 + Edge 工具栏偏亮（gap 小）
    # 不是 PPT 但有教学内容，保留
    if (bright_center > 0.75 and bright_edge > 0.55
            and edge_center_gap < 0.25 and contrast_center > 0.08):
        meta["reason"] = "browser PDF (Edge viewer)"
        return "browser_pdf", meta

    # 空白 PPT 编辑：对比度极低（全灰）+ 有缩略图栏 + 边缘不是黑屏幕
    # 灰色空白 PPT 的 bright_center 可达 0.82（浅灰），Office Ribbon 边缘 ≈ 0.35
    # 真正幻灯片放映边缘是黑的 (< 0.15)，用 bright_edge > 0.25 区分
    if (contrast_center < 0.10 and 0.45 < bright_center < 0.90
            and has_left_thumb and bright_edge > 0.25):
        meta["reason"] = "low contrast + left thumb + gray edge"
        return "ppt_blank", meta

    # 其它软件窗口：边缘中心没差（没有"幻灯片 vs 黑屏幕"边界）
    # 且中间不够暗（排除暗屏）、有一定对比度
    if (edge_center_gap < 0.15 and bright_center > 0.45
            and not has_left_thumb and contrast_center > 0.06):
        meta["reason"] = "uniform bright, no border"
        return "other_window", meta

    # PPT 放映模式：边缘深色 + 中间浅色（典型 gap > 0.40）
    if edge_center_gap > 0.40 and bright_center > 0.45:
        meta["reason"] = "black border + bright center"
        return "ppt_show", meta

    # PPT 编辑模式：有左侧缩略图栏 + 中间亮
    # bright_center ≥ 0.55 排除桌面截图（≈ 0.45 深蓝桌面背景误判为 thumb）
    if has_left_thumb and bright_center > 0.55:
        meta["reason"] = "left thumb + bright center (edit mode)"
        return "ppt_edit", meta

    # 兜底：边缘不暗、整体偏亮、有一定对比度
    if bright_center > 0.50 and contrast_center > 0.08:
        meta["reason"] = "bright + contrast (fallback)"
        return "ppt_show", meta

    meta["reason"] = "fallback suspicious"
    return "other_window", meta


def main():
    folders = sorted(d for d in os.listdir(ROOT)
                     if os.path.isdir(os.path.join(ROOT, d)))
    print(f"待分类 {len(folders)} 个文件夹\n")

    summary = {}
    for folder in folders:
        fpath = os.path.join(ROOT, folder)
        pages = sorted(f for f in os.listdir(fpath) if f.lower().endswith(".jpg"))
        if not pages:
            continue

        # 先算相邻 diff（16×16 下采样 L1 距离）
        diffs = []
        w = h = 16
        for i in range(1, len(pages)):
            a = np.asarray(Image.open(os.path.join(fpath, pages[i-1]))
                           .convert("L").resize((w, h)), dtype=np.float32) / 255.0
            b = np.asarray(Image.open(os.path.join(fpath, pages[i]))
                           .convert("L").resize((w, h)), dtype=np.float32) / 255.0
            diffs.append(float(np.abs(a - b).mean()))

        labels = []
        for pg in pages:
            lbl, meta = classify(os.path.join(fpath, pg))
            labels.append((pg, lbl, meta))

        # 去重：**暂时禁用** —— 811 张图/84MB 体积很小，
        # 每帧（哪怕只差光标位置）都是有效授课信息，
        # 不应因"和前一张相似"而丢弃。
        dup_flags = [False] * len(labels)

        cnt = collections.Counter(l for _, l, _ in labels)
        n_dup = sum(dup_flags)
        summary[folder] = {"pages": pages, "labels": labels, "diffs": diffs,
                           "dup_flags": dup_flags, "cnt": dict(cnt), "n_dup": n_dup}

        keep = (cnt.get("ppt_show", 0) + cnt.get("ppt_edit", 0)
                + cnt.get("browser_pdf", 0) - n_dup)
        print(f"{folder:<40} 总={len(pages):>3}  "
              f"放映={cnt.get('ppt_show',0):>3} 编辑={cnt.get('ppt_edit',0):>2}  "
              f"空白={cnt.get('ppt_blank',0):>2} 录屏器={cnt.get('recorder_ui',0):>2}  "
              f"其它={cnt.get('other_window',0):>2} 暗屏={cnt.get('dark_screen',0):>1}  "
              f"重复→{n_dup:>2}  ≈保留={keep:>3}")

    # 异常清单
    print("\n" + "=" * 90)
    print("非 PPT 样本（前 5 张 / 文件夹）：")
    print("=" * 90)
    for folder in sorted(summary):
        info = summary[folder]
        bad = []
        for pg, lbl, meta in info["labels"]:
            if lbl not in ("ppt_show", "ppt_edit"):
                bad.append((pg, lbl, meta))
        if bad:
            print(f"\n[{folder}]  非 PPT 共 {len(bad)} 张：")
            for pg, lbl, meta in bad[:5]:
                print(f"   {pg:<14} [{lbl:<14}]  bright={meta['bright_center']:.3f} "
                      f"gap={meta['edge_center_gap']:.3f} reason={meta.get('reason','')}")

    # 汇总
    print("\n" + "=" * 90)
    print("全库合计：")
    total_cnt = collections.Counter()
    total_dup = 0
    for folder, info in summary.items():
        total_cnt.update(info["cnt"])
        total_dup += info["n_dup"]
    total = sum(total_cnt.values())
    for lbl in ["ppt_show", "ppt_edit", "ppt_blank",
                "recorder_ui", "other_window", "dark_screen"]:
        c = total_cnt.get(lbl, 0)
        print(f"  {lbl:<15}  {c:>4}  ({c*100/total:.1f}%)")
    keep = total_cnt.get("ppt_show", 0) + total_cnt.get("ppt_edit", 0) - total_dup
    print(f"  去重丢弃              {total_dup:>4}")
    print(f"  最终保留（估算）      {keep:>4}  ({keep*100/total:.1f}%)")

    # 06 文件夹单独提示（全空白 PPT）
    for folder in summary:
        info = summary[folder]
        if info["cnt"].get("ppt_blank", 0) == info["pages"].__len__():
            print(f"\n⚠  {folder} 所有 {len(info['pages'])} 张都是空白 PPT 编辑界面，"
                  f"建议整文件夹丢弃")


if __name__ == "__main__":
    main()
