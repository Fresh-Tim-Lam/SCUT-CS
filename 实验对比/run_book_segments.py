# -*- coding: utf-8 -*-
"""教材 hybrid-engine 分段断点续跑（通用）。
用法: python run_book_segments.py <pdf> <out_base> <total_pages> [seg_size] [start_idx]
每段 SEG_SIZE 页输出到独立目录 seg_XX；跑完写 .done；重跑跳过已完成段。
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

from mineru.cli.client import main

PDF = sys.argv[1]
OUT_BASE = sys.argv[2]
TOTAL_PAGES = int(sys.argv[3]) if len(sys.argv) > 3 else 550
SEG_SIZE = int(sys.argv[4]) if len(sys.argv) > 4 else 40
START_IDX = int(sys.argv[5]) if len(sys.argv) > 5 else 0
LOGF = os.path.join(OUT_BASE, "run.log")

RANGES = []
start = 0
while start < TOTAL_PAGES:
    end = min(start + SEG_SIZE, TOTAL_PAGES) - 1
    RANGES.append((start, end))
    start += SEG_SIZE


def log(msg):
    line = time.strftime("[%H:%M:%S] ") + msg
    print(line, flush=True)
    with open(LOGF, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def seg_done(idx):
    out = os.path.join(OUT_BASE, f"seg_{idx:02d}")
    return os.path.exists(os.path.join(out, ".done"))


def run_all(start_idx=0):
    os.makedirs(OUT_BASE, exist_ok=True)
    log(f"book={PDF} pages={TOTAL_PAGES} segs={len(RANGES)} size={SEG_SIZE}")
    for idx, (s, e) in enumerate(RANGES):
        if idx < start_idx:
            continue
        out = os.path.join(OUT_BASE, f"seg_{idx:02d}")
        if seg_done(idx):
            log(f"seg_{idx:02d} pages {s}-{e}: skipped (done)")
            continue
        t0 = time.time()
        log(f"seg_{idx:02d} pages {s}-{e}: start")
        try:
            main.main(args=["-p", PDF, "-o", out, "-b", "hybrid-engine", "--effort", "high",
                            "-s", str(s), "-e", str(e)], standalone_mode=False)
        except Exception as exc:  # 单段失败不终止，记录后继续下一段
            log(f"seg_{idx:02d} pages {s}-{e}: FAILED {exc!r}")
            continue
        open(os.path.join(out, ".done"), "w").write("ok")
        dt = time.time() - t0
        log(f"seg_{idx:02d} pages {s}-{e}: done in {dt/60:.1f} min ({dt/(e-s+1):.1f} s/page)")


if __name__ == "__main__":
    run_all(START_IDX)
