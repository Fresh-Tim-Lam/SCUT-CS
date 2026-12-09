# -*- coding: utf-8 -*-
"""
ppt3 图片恢复（高效版）：
  1) 68 页一次性跑 hybrid-engine（失败页会中断 CLI，但成功页产物已落盘）
  2) 只对失败页逐页重试 hybrid，仍失败用 pipeline -m ocr 兜底
  3) 把产物中命中 ppt3.md 缺失名单的图片补回 .memoria/images（图片名是内容哈希，可重现）

用法: python ppt3_restore.py [--pipeline-only]
"""
import os
import re
import shutil
import sys

sys.path.insert(0, r"D:\AAA_Courses\mineru_deps")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

os.environ["PYTHONPATH"] = r"D:\AAA_Courses\mineru_deps" + os.pathsep + os.environ.get("PYTHONPATH", "")
os.environ.setdefault("MINERU_TOOLS_CONFIG_JSON", r"D:\AAA_Courses\models_cache\mineru.json")
os.environ.setdefault("MINERU_PROCESSING_WINDOW_SIZE", "2")
os.environ.setdefault("MODELSCOPE_CACHE", r"D:\AAA_Courses\models_cache")

from loguru import logger
from mineru.cli.client import main as mineru_main

KB = r"D:\AAA_Courses\数字通信原理"
SRC = os.path.join(KB, "img", "ppt3")
MD = os.path.join(KB, "img", "ppt3.md")
IMGS = os.path.join(KB, ".memoria", "images")
STAGE = r"D:\AAA_Courses\实验对比\ppt3_restore"
CAPTURE = os.path.join(STAGE, "mineru_error.log")
REF = re.compile(r"!\[[^\]]*\]\(<?([^)>\s]+)>?\)")
FAILED = re.compile(r"failed for task#\d+ \[([^\]]+)\]")


def source_pages():
    files = [f for f in os.listdir(SRC) if f.lower().endswith(".png")]

    def key(f):
        m = re.match(r"^下载 \((\d+)\)\.png$", f, re.I)
        return int(m.group(1)) + 1 if m else 0
    return [(f, os.path.join(SRC, f)) for f in sorted(files, key=key)]


def make_src(pairs, dst):
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(dst, exist_ok=True)
    for i, (_, p) in enumerate(pairs, 1):
        shutil.copy2(p, os.path.join(dst, f"{i:04d}.png"))
    return dst


def run(in_dir, out_dir, backend, method=None):
    args = ["-p", in_dir, "-o", out_dir, "-b", backend]
    if method:
        args += ["-m", method]
    if backend != "vlm-engine":
        args += ["--effort", "high"]
    open(CAPTURE, "a", encoding="utf-8").write(f"\n=== {' '.join(args)} ===\n")
    sid = logger.add(CAPTURE, level="ERROR", format="{message}")
    try:
        mineru_main.main(args=args, standalone_mode=False)
        ok = True
    except Exception as e:
        print(f"    [fail] {backend}: {str(e)[:80]}", flush=True)
        ok = False
    logger.remove(sid)
    return ok


def collect(out_dir):
    got = {}
    for root, _, files in os.walk(out_dir):
        if os.path.basename(root) == "images":
            for f in files:
                got[f] = os.path.join(root, f)
    return got


def main():
    refs = [os.path.basename(r) for r in REF.findall(open(MD, encoding="utf-8").read())]
    miss = [r for r in refs if not os.path.exists(os.path.join(IMGS, r))]
    pages = source_pages()
    print(f"[md] 引用 {len(refs)}，缺失 {len(miss)}；[src] 源页图 {len(pages)}", flush=True)
    if not miss:
        print("[done] 无缺失，退出")
        return

    work = os.path.join(STAGE, "work")
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work, exist_ok=True)

    def report(found, tag):
        hit = sorted(set(found) & set(miss))
        print(f"[{tag}] 命中 {len(hit)}/{len(miss)}", flush=True)
        return hit

    # 阶段 1：全量跑 hybrid
    all_src = make_src(pages, os.path.join(work, "all_src"))
    all_out = os.path.join(work, "all_out")
    print(f"[1/3] 全量 {len(pages)} 页 hybrid-engine ...", flush=True)
    run(all_src, all_out, "hybrid-engine")
    found = collect(all_out)
    hit = report(found, "1/3")

    # 阶段 2：从错误日志取失败页，逐页重试 hybrid
    failed_denoms = set()
    if os.path.exists(CAPTURE):
        for m in FAILED.finditer(open(CAPTURE, encoding="utf-8", errors="replace").read()):
            failed_denoms.add(m.group(1))
    print(f"[2/3] 失败页 {sorted(failed_denoms)} → 逐页重试 hybrid", flush=True)
    for name in sorted(failed_denoms):
        try:
            idx = int(name)
        except ValueError:
            continue
        if not (1 <= idx <= len(pages)):
            continue
        sdir = make_src([pages[idx - 1]], os.path.join(work, f"r{idx:04d}_src"))
        sout = os.path.join(work, f"r{idx:04d}_out")
        run(sdir, sout, "hybrid-engine")
        found.update(collect(sout))
    hit = report(found, "2/3")

    # 阶段 3：仍未命中的，用 pipeline -m ocr 兜底
    left = [m for m in miss if m not in found]
    if left:
        print(f"[3/3] 仍缺 {len(left)} 张 → pipeline -m ocr 全量兜底", flush=True)
        pout = os.path.join(work, "pipe_out")
        run(all_src, pout, "pipeline", "ocr")
        found.update(collect(pout))
        hit = report(found, "3/3")

    hit = sorted(set(found) & set(miss))
    copied = 0
    for name in hit:
        dst = os.path.join(IMGS, name)
        if not os.path.exists(dst):
            shutil.copy2(found[name], dst)
            copied += 1
    print(f"\n[结果] 产出图片 {len(found)} 张，命中 {len(hit)}/{len(miss)}，新补回 {copied} 张")
    rest = [m for m in miss if m not in hit]
    if rest:
        print(f"[结果] 仍缺 {len(rest)} 张：{rest[:5]}")


if __name__ == "__main__":
    main()
