# -*- coding: utf-8 -*-
"""现代操作系统 失败段补齐：5 个 20 页失败段拆 10 页补跑。用法: python run_os_fix2.py"""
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
LOGF = os.path.join(OUT_BASE, "run_fix.log")
SEGS = [
    ("seg_00b1", 20, 29), ("seg_00b2", 30, 39),
    ("seg_03a1", 120, 129), ("seg_03a2", 130, 139),
    ("seg_04a1", 160, 169), ("seg_04a2", 170, 179),
    ("seg_05b1", 220, 229), ("seg_05b2", 230, 239),
    ("seg_09a1", 360, 369), ("seg_09a2", 370, 379),
]


def log(msg):
    line = time.strftime("[%H:%M:%S] ") + msg
    print(line, flush=True)
    with open(LOGF, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def main():
    for name, s, e in SEGS:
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
    main()
