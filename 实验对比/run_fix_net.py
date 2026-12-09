# -*- coding: utf-8 -*-
"""计算机网络 失败段补齐：seg_02/03/05/09 各拆 2×20 页，断点续跑。
用法: python run_fix_net.py [start_idx]
"""
import os
import sys
import time

os.environ["PYTHONPATH"] = r"D:\AAA_Courses\mineru_deps" + os.pathsep + os.environ.get("PYTHONPATH", "")
sys.path.insert(0, r"D:\AAA_Courses\mineru_deps")
os.environ.setdefault("MINERU_PROCESSING_WINDOW_SIZE", "2")
os.environ.setdefault("MINERU_TOOLS_CONFIG_JSON", r"D:\AAA_Courses\models_cache\mineru.json")
os.environ.setdefault("MODELSCOPE_CACHE", r"D:\AAA_Courses\models_cache")

from mineru.cli.client import main as mineru_main

PDF = r"D:\AAA_Courses\计算机网路\计算机网络.pdf"
OUT_BASE = r"D:\AAA_Courses\实验对比\计算机网络_hybrid_full"
FIX = [  # (段名, start, end)
    ("seg_02a", 80, 99), ("seg_02b", 100, 119),
    ("seg_03a", 120, 139), ("seg_03b", 140, 159),
    ("seg_05a", 200, 219), ("seg_05b", 220, 239),
    ("seg_09a", 360, 379), ("seg_09b", 380, 399),
]
LOGF = os.path.join(OUT_BASE, "run_fix.log")


def log(msg):
    line = time.strftime("[%H:%M:%S] ") + msg
    print(line, flush=True)
    with open(LOGF, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def main(start_idx=0):
    ok_all = True
    for idx, (name, s, e) in enumerate(FIX):
        if idx < start_idx:
            continue
        out = os.path.join(OUT_BASE, name)
        if os.path.exists(os.path.join(out, ".done")):
            log(f"{name}: skip (done)")
            continue
        t0 = time.time()
        log(f"{name}: pages {s}-{e} start")
        try:
            mineru_main.main(args=["-p", PDF, "-o", out, "-b", "hybrid-engine", "--effort", "high",
                                   "-s", str(s), "-e", str(e)], standalone_mode=False)
        except Exception as exc:
            log(f"{name}: FAILED {exc!r}")
            ok_all = False
            continue
        open(os.path.join(out, ".done"), "w").write("ok")
        log(f"{name}: done in {(time.time()-t0)/60:.1f} min")
    log(f"补齐结束 ok_all={ok_all}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
