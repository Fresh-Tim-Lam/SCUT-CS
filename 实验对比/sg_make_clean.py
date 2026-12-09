# -*- coding: utf-8 -*-
"""
生成「软件工程课件_clean」：
  把 discard 清单排除后，原图 → clean 目录（复制，不动原图）。
  保持原文件夹结构、原文件名、原编号。
  写 clean_manifest.json 供追溯。

不动原图（只 shutil.copy2）。
"""
import collections
import json
import os
import shutil
import sys

sys.path.insert(0, r"D:\AAA_Courses\实验对比")
from sg_classify import classify

SRC_ROOT = r"D:\AAA_Courses\软件工程概论\软件工程课件"
DST_ROOT = r"D:\AAA_Courses\软件工程概论\软件工程课件_clean"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DISCARD_LABELS = {"ppt_blank", "recorder_ui", "other_window", "dark_screen"}


def main():
    os.makedirs(DST_ROOT, exist_ok=True)
    manifest = []
    summary = collections.Counter()
    per_folder = collections.OrderedDict()

    folders = sorted(d for d in os.listdir(SRC_ROOT)
                     if os.path.isdir(os.path.join(SRC_ROOT, d)))
    print(f"生成 {len(folders)} 个文件夹 → {DST_ROOT}\n")

    for folder in folders:
        fpath = os.path.join(SRC_ROOT, folder)
        pages = sorted(f for f in os.listdir(fpath) if f.lower().endswith(".jpg"))
        if not pages:
            continue

        kept, dropped = 0, 0
        dst_dir = os.path.join(DST_ROOT, folder)

        for pg in pages:
            src = os.path.join(fpath, pg)
            lbl, meta = classify(src)
            summary[lbl] += 1

            if lbl in DISCARD_LABELS:
                dropped += 1
                manifest.append({
                    "folder": folder, "file": pg, "action": "discard",
                    "label": lbl, "reason": meta.get("reason", ""),
                })
                continue

            if kept == 0:
                os.makedirs(dst_dir, exist_ok=True)
            shutil.copy2(src, os.path.join(dst_dir, pg))
            kept += 1
            manifest.append({
                "folder": folder, "file": pg, "action": "keep",
                "label": lbl, "reason": meta.get("reason", ""),
            })

        per_folder[folder] = {"total": len(pages), "kept": kept, "dropped": dropped}
        mark = "（全丢弃）" if kept == 0 else ""
        print(f"{folder:<40} 总={len(pages):>3}  保留={kept:>3}  丢弃={dropped:>3}{mark}")

    # 写 manifest
    mf = os.path.join(DST_ROOT, "_clean_manifest.json")
    with open(mf, "w", encoding="utf-8") as f:
        json.dump({
            "source_root": SRC_ROOT,
            "stats_by_label": dict(summary),
            "per_folder": per_folder,
            "items": manifest,
        }, f, ensure_ascii=False, indent=2)

    # 汇总
    total = sum(summary.values())
    kept_total = sum(1 for it in manifest if it["action"] == "keep")
    drop_total = sum(1 for it in manifest if it["action"] == "discard")
    print("\n" + "=" * 70)
    print(f"全库 {total} 张 → 保留 {kept_total} 张（{kept_total*100/total:.1f}%）"
          f" / 丢弃 {drop_total} 张（{drop_total*100/total:.1f}%）")
    print(f"\n按标签：")
    for lbl in ["ppt_show", "ppt_edit", "browser_pdf",
                "recorder_ui", "ppt_blank", "other_window", "dark_screen"]:
        c = summary.get(lbl, 0)
        if c:
            print(f"  {lbl:<15} {c:>4}")
    print(f"\n清单已写：{mf}")


if __name__ == "__main__":
    main()
