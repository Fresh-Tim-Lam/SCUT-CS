# -*- coding: utf-8 -*-
"""
课件 v2 重跑：MinerU hybrid-engine 分段跑 + 从 content_list.json 重建 md（供对比/替换）。

从 content_list 重建而非直接用它产出的 md，原因：
  - MinerU 已把版式元素标注为 header / footer / page_number（共 121 条），直接用它产出的 md
    会把右上角板块标签也当成标题，大纲因此混乱；
  - 真实标题是 text + text_level=2（66 条）；
  - equation 自带 LaTeX、table_body 是 HTML（可转管道表）、image 有独立路径。

用法: python ppt_v2_run.py <pdf> <标题> <输出md名> [seg_pages]
"""
import html
import os
import re
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

os.environ["PYTHONPATH"] = r"D:\AAA_Courses\mineru_deps" + os.pathsep + os.environ.get("PYTHONPATH", "")
os.environ.setdefault("MINERU_TOOLS_CONFIG_JSON", r"D:\AAA_Courses\models_cache\mineru.json")
os.environ.setdefault("MINERU_PROCESSING_WINDOW_SIZE", "2")
os.environ.setdefault("MODELSCOPE_CACHE", r"D:\AAA_Courses\models_cache")
sys.path.insert(0, r"D:\AAA_Courses\mineru_deps")
sys.path.insert(0, r"D:\AAA_Courses")

import json
import fitz
from mineru.cli.client import main as mineru_main
from convert_tables import table_to_md

PPT_DIR = r"D:\AAA_Courses\计算机图形学\ppt"
STAGE = r"D:\AAA_Courses\实验对比\图形学_ppt_stage\v2"
SEG_BASE = os.path.join(STAGE, "segments")
IMG_DIR = os.path.join(STAGE, "images")
MD_DIR = os.path.join(STAGE, "md")

CJK = r"\u4e00-\u9fff\u3000-\u303f\uff00-\uffef"
SKIP_TYPES = {"header", "footer", "page_number"}


def run_segment(pdf, start, end, out):
    if os.path.exists(os.path.join(out, ".done")):
        print(f"[skip] 已存在断点 {os.path.basename(out)}", flush=True)
        return os.path.join(out, ".done")
    os.makedirs(out, exist_ok=True)
    args = ["-p", pdf, "-o", out, "-b", "hybrid-engine", "-m", "txt",
            "--effort", "high", "-s", str(start), "-e", str(end)]
    print(f"[run] {' '.join(args)}", flush=True)
    try:
        mineru_main.main(args=args, standalone_mode=False)
    except Exception as e:
        print(f"[FAILED] {start}-{end}: {e!r}", flush=True)
        open(os.path.join(out, "FAILED"), "w").write(repr(e))
        return None
    open(os.path.join(out, ".done"), "w").write("ok")
    return os.path.join(out, ".done")


def norm(text):
    text = re.sub(r"<sup>(.*?)</sup>", r"^{\1}", text, flags=re.S)
    text = re.sub(r"<sub>(.*?)</sub>", r"_{\1}", text, flags=re.S)
    text = re.sub(r"<[a-zA-Z/][^>]{0,60}>", "", text)
    text = re.sub(r"<\|[^|]*\|>", "", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(rf"(?<=[{CJK}])[ \t]+(?=[{CJK}])", "", text)
    # PPT 主题的项目符号字形（Wingdings 的 Ø / ü）会被 MinerU 当作正文首字符，
    # 仅在行首且后随空白时剔除，避免误伤以 ü 开头的正常单词。
    text = re.sub(r"^[Øü][\s\u00a0]+", "", text)
    return text.strip()


def build_md(items, title, pdf_name, total_pages, verbose=False):
    out = [f"# {title}", "",
           f"> 来源：{pdf_name}（{total_pages} 页课件）",
           "> 说明：由 MinerU hybrid-engine 解析（版面分析 + 公式识别 + 插图裁切）；"
           "页眉页脚等版式元素已剔除，图片统一落位 `.memoria/images/`。", ""]
    stats = {"h": 0, "h3": 0, "p": 0, "eq": 0, "img": 0, "tbl": 0, "list": 0,
             "skip": 0, "label": 0, "chart": 0, "code": 0, "aside": 0}

    # 每页 bbox 自身范围作为坐标系参照（content_list 的坐标与 page_size 不同尺度）
    ext, maxh = {}, {}
    for it in items:
        bb = it.get("bbox")
        if not bb:
            continue
        pi = it.get("page_idx", 0)
        w, h = ext.get(pi, (0.0, 0.0))
        ext[pi] = (max(w, bb[2]), max(h, bb[3]))
        if it.get("type") == "text" and it.get("text_level") in (1, 2):
            maxh[pi] = max(maxh.get(pi, 0.0), bb[3] - bb[1])

    def is_corner_label(it):
        """右上角板块标签（幻灯片版式元素，MinerU 也标成 text_level=2，需降级）。"""
        bb = it.get("bbox")
        if not bb:
            return False
        W, H = ext.get(it.get("page_idx", 0), (1.0, 1.0))
        return bb[0] > 0.72 * W and bb[3] < 0.20 * H

    prev = None
    last_h2 = None
    for it in items:
        t = it.get("type")
        if t in SKIP_TYPES:
            stats["skip"] += 1
            continue
        if t == "text":
            body = norm(it.get("text", ""))
            if not body or body == prev:
                continue
            prev = body
            if it.get("text_level") in (1, 2) and not is_corner_label(it):
                # 幻灯片标题 bbox 高 74~82、页内子标题 31~55 → 按行高分级
                bb = it.get("bbox") or [0, 0, 0, 0]
                hh = bb[3] - bb[1]
                ref = maxh.get(it.get("page_idx", 0), hh) or hh
                lvl = 2 if hh >= 0.75 * ref else 3
                if lvl == 2 and body == last_h2:
                    continue          # 连续同名标题合并，避免 sidecar 锚点非唯一
                if lvl == 2:
                    last_h2 = body
                out += ["#" * lvl + f" {body}", ""]
                stats["h" if lvl == 2 else "h3"] += 1
            else:
                if it.get("text_level") in (1, 2):
                    stats["label"] += 1
                    if verbose:
                        print(f"  [降级版式标签] p{it.get('page_idx')} {body[:30]}", flush=True)
                out += [body, ""]
                stats["p"] += 1
        elif t == "equation":
            body = norm(it.get("text", ""))
            if body:
                out += [body, ""]
                stats["eq"] += 1
        elif t == "image":
            p = it.get("img_path", "")
            if not p:
                continue
            cap = " ".join(norm(c) for c in (it.get("image_caption") or []))
            foot = " ".join(norm(c) for c in (it.get("image_footnote") or []))
            out += [f"![](.memoria/images/{os.path.basename(p)})", ""]
            if cap:
                out += [cap, ""]
            if foot:
                out += [foot, ""]
            stats["img"] += 1
            prev = None
        elif t == "table":
            raw = it.get("table_body") or ""
            md, ok = "", False
            if raw:
                try:
                    md, n = re.subn(r"<table>.*?</table>", table_to_md, raw, flags=re.S)
                    ok = n > 0 and "|" in md
                except Exception as e:
                    print(f"  [warn] 表格转换失败，改用表格截图：{e!r}", flush=True)
            cap = " ".join(norm(c) for c in (it.get("table_caption") or []))
            if cap:
                out += [cap, ""]
            if ok and md.strip():
                out += [md.strip(), ""]
            elif it.get("img_path"):
                out += [f"![](.memoria/images/{os.path.basename(it['img_path'])})", ""]
                stats["img"] += 1
            stats["tbl"] += 1
            prev = None
        elif t == "list":
            for li in (it.get("list_items") or []):
                li = norm(li)
                if li:
                    out.append(f"- {li}")
            out.append("")
            stats["list"] += 1
            prev = None
        elif t == "code":
            body = (it.get("code_body") or "").strip()
            cap = " ".join(norm(c) for c in (it.get("code_caption") or []))
            if cap:
                out += [cap, ""]
            if body:
                out += [body, ""]
                stats["code"] += 1
            prev = None
        elif t == "chart":
            # 图表：图本身才是内容，MinerU 附带的 content 是它自己重建的数据表（常为占位空值），
            # 不写入正文以免注入噪声；仅保留截图与图题。
            p = it.get("img_path", "")
            if not p:
                continue
            cap = " ".join(norm(c) for c in (it.get("chart_caption") or []))
            out += [f"![](.memoria/images/{os.path.basename(p)})", ""]
            if cap:
                out += [cap, ""]
            stats["chart"] += 1
            prev = None
        elif t == "aside_text":
            body = norm(it.get("text", ""))
            if body:
                out += [f"> {body}", ""]      # 边栏注（图片出处 / 页码引用）→ 引用块
                stats["aside"] += 1
            prev = None
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    return text, stats


def main():
    import argparse
    ap = argparse.ArgumentParser(description="课件 PDF -> content_list 重建 md")
    ap.add_argument("pdf", help="PDF 文件名（或绝对路径）")
    ap.add_argument("title", help="md 的 H1 标题")
    ap.add_argument("out_md", help="输出 md 文件名（写到 <stage>/md/）")
    ap.add_argument("seg_pages", nargs="?", type=int, default=31, help="每段页数，默认 31")
    ap.add_argument("--src-dir", default=PPT_DIR, help="PDF 所在目录")
    ap.add_argument("--stage", default=STAGE, help="暂存根目录（segments/images/md 都放这里）")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()

    global SEG_BASE, IMG_DIR, MD_DIR
    if a.stage != STAGE:
        SEG_BASE = os.path.join(a.stage, "segments")
        IMG_DIR = os.path.join(a.stage, "images")
        MD_DIR = os.path.join(a.stage, "md")
    pdf = a.pdf if os.path.isabs(a.pdf) else os.path.join(a.src_dir, a.pdf)
    if not os.path.exists(pdf):
        print(f"[abort] 找不到 PDF: {pdf}", flush=True)
        return
    pdf_name, title, out_md, seg_pages = os.path.basename(pdf), a.title, a.out_md, a.seg_pages
    stem = os.path.splitext(pdf_name)[0]

    for d in (SEG_BASE, IMG_DIR, MD_DIR):
        os.makedirs(d, exist_ok=True)

    total = fitz.open(pdf).page_count
    segs = [(s, min(s + seg_pages - 1, total - 1)) for s in range(0, total, seg_pages)]
    print(f"[deck] {pdf_name} 共 {total} 页 -> 分段 {segs}", flush=True)

    items = []
    for s, e in segs:
        out = os.path.join(SEG_BASE, f"{stem}_seg_{s:03d}")
        done = run_segment(pdf, s, e, out)
        if not done:
            continue
        cl = None
        for root, _, files in os.walk(out):
            for fn in files:
                if fn.endswith("_content_list.json"):
                    cl = os.path.join(root, fn)
        if not cl:
            print(f"[warn] 段 {s} 未找到 content_list.json", flush=True)
            continue
        with open(cl, encoding="utf-8") as f:
            batch = json.load(f)
        offset = s
        for it in batch:
            it["page_idx"] = it.get("page_idx", 0) + offset
        items += batch
        print(f"[ok] 段 {s}-{e} 载入 {len(batch)} 条目", flush=True)

    if not items:
        print("[abort] 无可用产物", flush=True)
        return

    text, stats = build_md(items, title, pdf_name, total, verbose=a.verbose)

    refs = re.findall(r"!\[\]\(<?([^)>\s]+)>?\)", text)
    # 注意：IMG_DIR 为 5 讲共用，不能在这里清理（否则会删掉其它讲次的图）；
    # 未被引用的残留由 ppt_v2_deploy.py 统一处理。
    want = set(os.path.basename(r) for r in refs)
    copied, missing = 0, []
    for name in sorted(want):
        dst = os.path.join(IMG_DIR, name)
        if os.path.exists(dst):
            continue
        for s, e in segs:
            src = os.path.join(SEG_BASE, f"{stem}_seg_{s:03d}", stem, "hybrid_txt", "images", name)
            if os.path.exists(src):
                shutil.copy2(src, dst)
                copied += 1
                break
        else:
            missing.append(name)

    with open(os.path.join(MD_DIR, out_md), "w", encoding="utf-8") as f:
        f.write(text)

    print(f"\n[结果] 标题={stats['h']} 段落={stats['p']} 公式={stats['eq']} "
          f"图片={stats['img']} 图表={stats['chart']} 代码={stats['code']} 边栏注={stats['aside']} "
          f"表格={stats['tbl']} 列表={stats['list']} "
          f"剔除版式条目={stats['skip']} 降级板块标签={stats['label']}")
    print(f"[结果] 引用 {len(refs)} 处，唯一 {len(set(refs))}，新拷图片 {copied}，缺失 {len(missing)}")
    if missing:
        print(f"[警告] 未找到: {missing[:5]}")
    print(f"[结果] md -> {os.path.join(MD_DIR, out_md)}  ({len(text)} 字符)")


if __name__ == "__main__":
    main()
