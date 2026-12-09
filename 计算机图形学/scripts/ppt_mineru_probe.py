# -*- coding: utf-8 -*-
"""质量探针：对同一批公式密集页，分别用 pipeline / hybrid-engine 跑 MinerU，
输出 md 供人对比（对比文字层抽取 vs MinerU 的公式/版面质量）。

用法: python ppt_mineru_probe.py <pdf> <start0based> <end0based> <backend> <outdir>
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

os.environ["PYTHONPATH"] = r"D:\AAA_Courses\mineru_deps" + os.pathsep + os.environ.get("PYTHONPATH", "")
os.environ.setdefault("MINERU_TOOLS_CONFIG_JSON", r"D:\AAA_Courses\models_cache\mineru.json")
os.environ.setdefault("MINERU_PROCESSING_WINDOW_SIZE", "2")
os.environ.setdefault("MODELSCOPE_CACHE", r"D:\AAA_Courses\models_cache")
sys.path.insert(0, r"D:\AAA_Courses\mineru_deps")

from mineru.cli.client import main as mineru_main


def run(pdf, start, end, backend, out, method=None):
    args = ["-p", pdf, "-o", out, "-b", backend, "-s", str(start), "-e", str(end)]
    if method:
        args += ["-m", method]
    if backend == "hybrid-engine":
        args += ["--effort", "high"]
    print(f"[run] {' '.join(args)}", flush=True)
    mineru_main.main(args=args, standalone_mode=False)
    print("[done]", out, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5],
        sys.argv[6] if len(sys.argv) > 6 else None)
