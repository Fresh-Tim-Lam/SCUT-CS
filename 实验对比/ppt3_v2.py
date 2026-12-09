# -*- coding: utf-8 -*-
"""
用 v2 路线重跑 数字通信原理 img/ppt3（68 页整页图片课件）：
  hybrid-engine 分段跑（输入为图片目录，用 auto 方法：正文走 OCR/VLM 读取）
  → 从 content_list.json 重建 md（丢弃 header/footer/page_number、按 bbox 行高分级标题）
  → 只拷被引用的图到暂存区，供后续落位替换 img/ppt3.md。
"""
import json
import os
import re
import shutil
import sys

sys.path.insert(0, r"D:\AAA_Courses\mineru_deps")
sys.path.insert(0, r"D:\AAA_Courses\实验对比")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

os.environ["PYTHONPATH"] = r"D:\AAA_Courses\mineru_deps" + os.pathsep + os.environ.get("PYTHONPATH", "")
os.environ.setdefault("MINERU_TOOLS_CONFIG_JSON", r"D:\AAA_Courses\models_cache\mineru.json")
os.environ.setdefault("MINERU_PROCESSING_WINDOW_SIZE", "2")
os.environ.setdefault("MODELSCOPE_CACHE", r"D:\AAA_Courses\models_cache")

from loguru import logger
from mineru.cli.client import main as mineru_main

sys.path.insert(0, r"D:\AAA_Courses\计算机图形学\scripts")
import ppt_v2_run as V          # 复用 build_md / norm

KB = r"D:\AAA_Courses\数字通信原理"
SRC = os.path.join(KB, "img", "ppt3")
STAGE = r"D:\AAA_Courses\实验对比\ppt3_v2"
SEG_DIR = os.path.join(STAGE, "segments")
IMG_DIR = os.path.join(STAGE, "images")
MD_DIR = os.path.join(STAGE, "md")
TITLE = "数字通信原理 课件三"
SEG = 8
CAPTURE = os.path.join(STAGE, "mineru_error.log")


def ordered_pages():
    """prepare_ppt.py 的排序规则：下载.png=第1页、下载 (N).png 递增。"""
    files = [f for f in os.listdir(SRC) if f.lower().endswith(".png")]

    def key(f):
        m = re.match(r"^下载 \((\d+)\)\.png$", f, re.I)
        return int(m.group(1)) + 1 if m else 0
    return [os.path.join(SRC, f) for f in sorted(files, key=key)]


def run_dir(in_dir, out_dir):
    os.makedirs(os.path.dirname(CAPTURE), exist_ok=True)
    open(CAPTURE, "a", encoding="utf-8").write(f"\n=== {in_dir} ===\n")
    sid = logger.add(CAPTURE, level="ERROR", format="{message}")
    # 页图课件没有文字层，OCR 本就必需；pipeline 无 VLM 张量 bug / 挂死风险，且快得多
    args = ["-p", in_dir, "-o", out_dir, "-b", "pipeline", "-m", "ocr"]
    print(f"[run] {' '.join(args)}", flush=True)
    try:
        mineru_main.main(args=args, standalone_mode=False)
        return True
    except Exception as e:
        print(f"    [fail] {str(e)[:90]}", flush=True)
        return False
    finally:
        logger.remove(sid)


def main():
    pages = ordered_pages()
    print(f"[deck] 源页图 {len(pages)} 张", flush=True)
    for d in (SEG_DIR, IMG_DIR, MD_DIR):
        os.makedirs(d, exist_ok=True)

    items = []
    for si, start in enumerate(range(0, len(pages), SEG)):
        batch = pages[start:start + SEG]
        sdir = os.path.join(SEG_DIR, f"src_{si:02d}")
        sout = os.path.join(SEG_DIR, f"out_{si:02d}")
        shutil.rmtree(sdir, ignore_errors=True)
        os.makedirs(sdir, exist_ok=True)
        for i, p in enumerate(batch, 1):
            shutil.copy2(p, os.path.join(sdir, f"{i:04d}.png"))

        if os.path.exists(os.path.join(sout, ".done")):
            print(f"[skip] 段 {si} 已有断点", flush=True)
        else:
            shutil.rmtree(sout, ignore_errors=True)
            print(f"[段 {si}] {len(batch)} 页 hybrid-engine ...", flush=True)
            ok = run_dir(sdir, sout)
            if not ok:
                continue
            open(os.path.join(sout, ".done"), "w").write("ok")

        cl = None
        cls = []
        for root, _, files in os.walk(sout):
            for fn in files:
                if fn.endswith("_content_list.json"):
                    cls.append(os.path.join(root, fn))
        if not cls:
            print(f"[warn] 段 {si} 无 content_list.json", flush=True)
            continue
        # 图片目录输入时 MinerU 会「每页一个文档」，需要把全部 content_list 合并；
        # 文档目录名即源页序号（0001、0002…），据此还原全局页号。
        def docno(p):
            m = re.search(r"(\d+)_content_list\.json$", os.path.basename(p))
            return int(m.group(1)) if m else 0
        n_items = 0
        for p in sorted(cls, key=docno):
            batch_items = json.load(open(p, encoding="utf-8"))
            base = start + max(0, docno(p) - 1)
            for it in batch_items:
                it["page_idx"] = it.get("page_idx", 0) + base
            items += batch_items
            n_items += len(batch_items)
        print(f"[段 {si}] 合并 {len(cls)} 份 content_list，共 {n_items} 条目", flush=True)

    if not items:
        print("[abort] 无产物", flush=True)
        return

    text, stats = V.build_md(items, TITLE, "img/ppt3", len(pages))
    refs = re.findall(r"!\[\]\(<?([^)>\s]+)>?\)", text)
    want = set(os.path.basename(r) for r in refs)
    # 建立 段产物里所有图片的 名字->路径 映射（不假设 MinerU 的子目录名）
    pool = {}
    for si in range(len(range(0, len(pages), SEG))):
        base = os.path.join(SEG_DIR, f"out_{si:02d}")
        for root, _, files in os.walk(base):
            if os.path.basename(root) == "images":
                for fn in files:
                    pool[fn] = os.path.join(root, fn)
    copied, missing = 0, []
    for name in sorted(want):
        dst = os.path.join(IMG_DIR, name)
        if os.path.exists(dst):
            continue
        if name in pool:
            shutil.copy2(pool[name], dst)
            copied += 1
        else:
            missing.append(name)

    with open(os.path.join(MD_DIR, "ppt3.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(f"\n[结果] 标题={stats['h']} 子标题={stats['h3']} 段落={stats['p']} "
          f"公式={stats['eq']} 图片={stats['img']} 表格={stats['tbl']} 列表={stats['list']} "
          f"剔除版式={stats['skip']}")
    print(f"[结果] 引用 {len(refs)} 唯一 {len(set(refs))} 新拷图 {copied} 缺失 {len(missing)}")
    if missing:
        print(f"[警告] 未找到: {missing[:5]}")
    print(f"[结果] md -> {os.path.join(MD_DIR, 'ppt3.md')} ({len(text)} 字符)")


if __name__ == "__main__":
    main()
