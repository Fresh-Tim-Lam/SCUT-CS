# -*- coding: utf-8 -*-
"""
把分类器判定为"丢弃"的图片拷贝到独立目录供人工查验。
不动原图（只复制），每张保留来源路径 + 分类标签。
去重帧也放进去，标注 duplicate_of_prev。
"""
import collections
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, r"D:\AAA_Courses\实验对比")
from sg_classify import classify

SRC_ROOT = r"D:\AAA_Courses\软件工程概论\软件工程课件"
DST_ROOT = r"D:\AAA_Courses\软件工程概论\软件工程课件_discarded"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DISCARD_LABELS = {"ppt_blank", "recorder_ui", "other_window", "dark_screen"}
KEEP_LABELS = {"ppt_show", "ppt_edit", "browser_pdf"}


def main():
    os.makedirs(DST_ROOT, exist_ok=True)
    manifest = []
    stats = collections.Counter()

    folders = sorted(d for d in os.listdir(SRC_ROOT)
                     if os.path.isdir(os.path.join(SRC_ROOT, d)))
    print(f"扫描 {len(folders)} 个文件夹 → {DST_ROOT}")

    for folder in folders:
        fpath = os.path.join(SRC_ROOT, folder)
        pages = sorted(f for f in os.listdir(fpath) if f.lower().endswith(".jpg"))
        if not pages:
            continue

        # 相邻 diff
        diffs = []
        for i in range(1, len(pages)):
            a = np.asarray(Image.open(os.path.join(fpath, pages[i-1]))
                           .convert("L").resize((16, 16)), dtype=np.float32) / 255.0
            b = np.asarray(Image.open(os.path.join(fpath, pages[i]))
                           .convert("L").resize((16, 16)), dtype=np.float32) / 255.0
            diffs.append(float(np.abs(a - b).mean()))

        for i, pg in enumerate(pages):
            src = os.path.join(fpath, pg)
            lbl, meta = classify(src)

            dup = False  # 去重暂时禁用：每帧都是授课信息
            lbl_after = lbl

            is_discard = lbl in DISCARD_LABELS or dup
            if not is_discard:
                continue

            stats[lbl_after] += 1
            # 保留原始目录结构 + 在文件名上附加标签
            dst_dir = os.path.join(DST_ROOT, folder)
            os.makedirs(dst_dir, exist_ok=True)
            dst_name = pg.replace(".jpg", f"__{lbl_after}.jpg")
            dst = os.path.join(dst_dir, dst_name)
            shutil.copy2(src, dst)

            manifest.append({
                "folder": folder,
                "file": pg,
                "label": lbl,
                "label_after": lbl_after,
                "diff_prev": diffs[i-1] if i > 0 else None,
                "reason": meta.get("reason", ""),
                "bright_center": round(meta["bright_center"], 3),
                "edge_center_gap": round(meta["edge_center_gap"], 3),
                "source_path": src,
                "dst_path": dst,
            })

    # 写 manifest + 统计
    mf = os.path.join(DST_ROOT, "_discard_manifest.json")
    with open(mf, "w", encoding="utf-8") as f:
        json.dump({"total": len(manifest), "stats": dict(stats),
                   "items": manifest}, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 60)
    print(f"合计丢弃 {len(manifest)} 张：")
    for k, v in sorted(stats.items()):
        print(f"  {k:<20} {v:>4}")
    print(f"\n清单已写：{mf}")


if __name__ == "__main__":
    main()
