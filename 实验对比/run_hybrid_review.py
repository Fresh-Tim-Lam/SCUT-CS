# -*- coding: utf-8 -*-
"""hybrid-engine 复核+计时：段A(abs11-13 大表页) 与 段B(abs200-205 随机正文)。"""
import os
import sys
import time

os.environ["PYTHONPATH"] = r"D:\AAA_Courses\mineru_deps" + os.pathsep + os.environ.get("PYTHONPATH", "")
sys.path.insert(0, r"D:\AAA_Courses\mineru_deps")
os.environ.setdefault("MINERU_PROCESSING_WINDOW_SIZE", "2")
os.environ.setdefault("MINERU_TOOLS_CONFIG_JSON", r"D:\AAA_Courses\models_cache\mineru.json")
os.environ.setdefault("MODELSCOPE_CACHE", r"D:\AAA_Courses\models_cache")

from mineru.cli.client import main

PDF = r"D:\AAA_Courses\数字通信原理\数字通信原理.pdf"
OUT_BASE = r"D:\AAA_Courses\实验对比"

SEGS = [
    ("hybrid_review_a", 11, 13),    # 大表格页(符号说明表)
    ("hybrid_review_b", 200, 205),  # 随机正文/公式页
]


def run_segs():
    for name, s, e in SEGS:
        out = os.path.join(OUT_BASE, name)
        t0 = time.time()
        print(f"\n=== {name}: pages abs {s}-{e} start ===", flush=True)
        main.main(args=["-p", PDF, "-o", out, "-b", "hybrid-engine", "--effort", "high",
                        "-s", str(s), "-e", str(e)], standalone_mode=False)
        dt = time.time() - t0
        n = e - s + 1
        print(f"=== {name} done in {dt:.1f}s  => {dt/n:.1f}s/page ({n} pages) ===", flush=True)


if __name__ == "__main__":
    run_segs()
