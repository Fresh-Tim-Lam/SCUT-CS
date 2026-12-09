# -*- coding: utf-8 -*-
"""现代操作系统 20 页粒度分段断点续跑（seg_01 40页已完成保留跳过）。
用法: python run_os_all.py [start_idx]
"""
import os
import sys
import time

os.environ["PYTHONPATH"] = r"D:\AAA_Courses\mineru_deps" + os.pathsep + os.environ.get("PYTHONPATH", "")
sys.path.insert(0, r"D:\AAA_Courses\mineru_deps")
os.environ.setdefault("MINERU_PROCESSING_WINDOW_SIZE", "2")
os.environ.setdefault("MINERU_TOOLS_CONFIG_JSON", r"D:\AAA_Courses\models_cache\mineru.json")
os.environ.setdefault("MODELSCOPE_CACHE", r"D:\AAA_Courses\models_cache")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mineru.cli.client import main as mineru_main

PDF = r"D:\AAA_Courses\现代操作系统\现代操作系统.pdf"
OUT_BASE = r"D:\AAA_Courses\实验对比\操作系统_hybrid_full"
LOGF = os.path.join(OUT_BASE, "run_small.log")

# (段名, 起始页, 结束页)  0 基
SEGS = [
    ("seg_00a", 0, 19), ("seg_00b", 20, 39), ("seg_01", 40, 79),
    ("seg_02a", 80, 99), ("seg_02b", 100, 119),
    ("seg_03a", 120, 139), ("seg_03b", 140, 159),
    ("seg_04a", 160, 179), ("seg_04b", 180, 199),
    ("seg_05a", 200, 219), ("seg_05b", 220, 239),
    ("seg_06a", 240, 259), ("seg_06b", 260, 279),
    ("seg_07a", 280, 299), ("seg_07b", 300, 319),
    ("seg_08a", 320, 339), ("seg_08b", 340, 359),
    ("seg_09a", 360, 379), ("seg_09b", 380, 399),
    ("seg_10a", 400, 419), ("seg_10b", 420, 439),
    ("seg_11a", 440, 459), ("seg_11b", 460, 479),
    ("seg_12a", 480, 499), ("seg_12b", 500, 519),
    ("seg_13a", 520, 539), ("seg_13b", 540, 559),
    ("seg_14a", 560, 579), ("seg_14b", 580, 599),
    ("seg_15a", 600, 619), ("seg_15b", 620, 625),
]


def log(msg):
    line = time.strftime("[%H:%M:%S] ") + msg
    print(line, flush=True)
    with open(LOGF, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def main(start_idx=0):
    for idx, (name, s, e) in enumerate(SEGS):
        if idx < start_idx:
            continue
        out = os.path.join(OUT_BASE, name)
        if os.path.exists(os.path.join(out, ".done")):
            log(f"{name} pages {s}-{e}: skip (done)")
            continue
        t0 = time.time()
        log(f"{name} pages {s}-{e}: start")
        try:
            mineru_main.main(args=["-p", PDF, "-o", out, "-b", "hybrid-engine", "--effort", "high",
                                   "-s", str(s), "-e", str(e)], standalone_mode=False)
        except Exception as exc:
            log(f"{name} pages {s}-{e}: FAILED {exc!r}")
            continue
        open(os.path.join(out, ".done"), "w").write("ok")
        log(f"{name}: done in {(time.time()-t0)/60:.1f} min")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
