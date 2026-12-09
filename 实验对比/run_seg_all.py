# -*- coding: utf-8 -*-
"""软件工程概论 hybrid-engine 20页粒度分段断点续跑。
用法: python run_seg_all.py [start_idx]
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

PDF = r"D:\AAA_Courses\软件工程概论\软件工程概论.pdf"
OUT_BASE = r"D:\AAA_Courses\实验对比\软工_hybrid_full"
LOGF = os.path.join(OUT_BASE, "run.log")
SEGS = [(f"seg_{i:02d}", i * 20, min(i * 20 + 19, 395)) for i in range(20)]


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
