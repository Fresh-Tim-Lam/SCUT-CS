# -*- coding: utf-8 -*-
"""软件工程概论 seg_11a2(225-229)：VLM 挂死页改用 pipeline 兜底。"""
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
LOGF = os.path.join(OUT_BASE, "run_fix3.log")
NAME, S, E = "seg_11a2", 225, 229


def log(msg):
    line = time.strftime("[%H:%M:%S] ") + msg
    print(line, flush=True)
    with open(LOGF, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def main():
    out = os.path.join(OUT_BASE, NAME)
    if os.path.exists(os.path.join(out, ".done")):
        log(f"{NAME}: skip (done)")
        return
    t0 = time.time()
    log(f"{NAME} pages {S}-{E}: start (pipeline ocr)")
    try:
        mineru_main.main(args=["-p", PDF, "-o", out, "-b", "pipeline", "-m", "ocr",
                               "-s", str(S), "-e", str(E)], standalone_mode=False)
    except Exception as exc:
        log(f"{NAME}: FAILED {exc!r}")
        return
    open(os.path.join(out, ".done"), "w").write("ok")
    log(f"{NAME}: done in {(time.time()-t0)/60:.1f} min")


if __name__ == "__main__":
    main()
