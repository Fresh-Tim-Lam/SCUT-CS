# -*- coding: utf-8 -*-
"""用 hybrid-engine 把一组图片(目录)解析为 md。用法: run_ppt.py <src_dir> <out_dir>"""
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

src = sys.argv[1]
out = sys.argv[2]
backend = sys.argv[3] if len(sys.argv) > 3 else "hybrid-engine"
t0 = time.time()
args = ["-p", src, "-o", out, "-b", backend]
if backend == "vlm-engine":  # vlm-engine 不接受 effort 参数
    pass
else:
    args += ["--effort", "high"]
    if backend == "pipeline":
        args += ["-m", "ocr"]
mineru_main.main(args=args, standalone_mode=False)
print(f"done in {(time.time()-t0)/60:.1f} min", flush=True)
