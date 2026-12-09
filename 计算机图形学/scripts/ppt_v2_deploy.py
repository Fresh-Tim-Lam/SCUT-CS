# -*- coding: utf-8 -*-
"""
课件 v2 落位：v2 暂存产物 -> 知识库（ppt/ + .memoria/images/ + .memoria/sidecars/ppt/）。

与 v1 的差别：
  - 图片名沿用 MinerU 内容哈希名（与既有知识库图片同构）；
  - KP 只取 `##`（幻灯片标题），`###` 页内子标题并入所属 KP 的 range；
  - range.end 锚点仍要求「首次出现行号 >= 起始行号」（避免解析器报 end_before_start）。

默认只预演；加 --apply 才写入。
"""
import argparse
import hashlib
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ocr_deps"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import yaml

KB = r"D:\AAA_Courses\计算机图形学"
STAGE = r"D:\AAA_Courses\实验对比\图形学_ppt_stage\v2"
SRC_MD = os.path.join(STAGE, "md")
SRC_IMG = os.path.join(STAGE, "images")

DST_MD = os.path.join(KB, "ppt")
DST_IMG = os.path.join(KB, ".memoria", "images")
DST_SC = os.path.join(KB, ".memoria", "sidecars", "ppt")

LECTURES = [
    ("l1", "01_第一讲_从像素到虚拟世界.md"),
    ("l2", "02_第二讲_图形学的数学基础.md"),
    ("l3", "03_第三讲_变换、相机与投影.md"),
    ("l4", "04_第四讲_变换、相机与投影.md"),
    ("l5", "05_第五讲_光栅化、采样与抗锯齿.md"),
    ("sc", "线段与多边形扫描转换.md"),
]
IMG_REF = re.compile(r"!\[[^\]]*\]\(<?([^)>\s]+)>?\)")


def slug(text):
    s = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text, flags=re.UNICODE)
    return re.sub(r"-{2,}", "-", s).strip("-")[:36].strip("-") or "kp"


def build_sidecar(key, fname, lines, sub="ppt"):
    """KP = 幻灯片标题（`##`）；`###` 页内子标题并入所属 KP 的 range。

    空正文的标题不建 KP：MinerU 偶把子项误标为标题，会出现「标题后无内容」的退化情形，
    这种 range 既无意义、锚点也无法唯一。
    同理，「目录/大纲」类幻灯片的重现（标题与正文行在更早处已出现）也不建 KP。
    """
    heads = [i for i, l in enumerate(lines) if l.startswith("## ")]
    first_occ = {}
    for i, l in enumerate(lines):
        first_occ.setdefault(l, i)

    kps, seen, skipped = [], {}, 0
    for n, hi in enumerate(heads):
        nxt = heads[n + 1] if n + 1 < len(heads) else len(lines)
        name = lines[hi][3:].strip()
        body = [i for i in range(hi + 1, nxt) if lines[i].strip()]
        if not body:
            skipped += 1
            continue

        end = None
        for i in reversed(body):
            if not lines[i].startswith("![") and first_occ[lines[i]] >= hi:
                end = i
                break
        if end is None:
            for i in reversed(body):
                if first_occ[lines[i]] >= hi:
                    end = i
                    break
        if end is None:
            # 「目录/大纲」类幻灯片在课件里会反复重现，其标题与正文行在文件更早处已出现过，
            # 这种端点的首次出现位置必然早于起始行（Memoria 会解析到错误行 → end_before_start）。
            # 首次出现的那张已建 KP，此处直接跳过。
            skipped += 1
            continue

        base = f"{sub}-{key}-{len(kps) + 1:02d}-{slug(name)}"
        seen[base] = seen.get(base, 0) + 1
        kp_id = base if seen[base] == 1 else f"{base}-{seen[base]}"
        kps.append({
            "id": kp_id,
            "name": name,
            "range": {
                "start": {"snippet": lines[hi], "line_hint": hi + 1},
                "end": {"snippet": lines[end], "line_hint": end + 1},
            },
        })
    return {"schema_version": 1, "file": f"{sub}/{fname}",
            "knowledge_points": kps}, skipped


def check(fname, text, lines, sidecar):
    errs, warns = [], []
    refs = IMG_REF.findall(text)
    dup = [r for r in set(refs) if refs.count(r) > 1]
    if dup:
        errs.append(f"重复引用 {len(dup)} 个：{dup[:3]}")
    missing = [r for r in refs if not os.path.exists(os.path.join(SRC_IMG, os.path.basename(r)))]
    if missing:
        errs.append(f"暂存区缺图 {len(missing)} 个：{missing[:3]}")
    if any(".." in r for r in refs):
        errs.append("存在含 '..' 的引用")
    for bad, label in (("<!--", "HTML 注释"), ("<details", "<details>"),
                       ("<summary", "<summary>"), ("<table", "<table>"),
                       ("<|", "<|token|>"), ("<sup>", "<sup>"), ("<sub>", "<sub>")):
        if bad in text:
            errs.append(f"残留 {label}")

    first_occ = {}
    for i, l in enumerate(lines):
        first_occ.setdefault(l, i)
    for kp in sidecar["knowledge_points"]:
        st, en = kp["range"]["start"], kp["range"]["end"]
        for edge, d in (("start", st), ("end", en)):
            sn, lh = d["snippet"], d["line_hint"]
            if sn not in first_occ:
                errs.append(f"[{kp['id']}] {edge} snippet 无法匹配：{sn[:40]}")
            elif not (1 <= lh <= len(lines)) or lines[lh - 1] != sn:
                errs.append(f"[{kp['id']}] {edge} line_hint={lh} 与正文不符")
        hi = st["line_hint"] - 1
        if first_occ.get(en["snippet"], -1) < hi:
            errs.append(f"[{kp['id']}] end 首次出现早于起始行 → end_before_start")
        if not en["snippet"].strip():
            errs.append(f"[{kp['id']}] end 为空行")
    return refs, errs, warns


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="content_list 重建产物 -> 知识库落位")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--kb", default=KB, help="目标知识库根目录")
    ap.add_argument("--stage", default=STAGE, help="暂存根目录（读 <stage>/md 与 <stage>/images）")
    ap.add_argument("--dst-sub", default="ppt", help="md 落地子目录（图形学=ppt，数字通信原理=img）")
    ap.add_argument("--pair", action="append",
                    help="key=md文件名，可重复；省略则用内置 LECTURES")
    args = ap.parse_args()

    global SRC_MD, SRC_IMG, DST_MD, DST_IMG, DST_SC
    if (args.stage, args.kb, args.dst_sub) != (STAGE, KB, "ppt"):
        SRC_MD = os.path.join(args.stage, "md")
        SRC_IMG = os.path.join(args.stage, "images")
        DST_MD = os.path.join(args.kb, args.dst_sub)
        DST_IMG = os.path.join(args.kb, ".memoria", "images")
        DST_SC = os.path.join(args.kb, ".memoria", "sidecars", args.dst_sub)
    lectures = [tuple(p.split("=", 1)) for p in args.pair] if args.pair else LECTURES
    sub = args.dst_sub

    total_refs, total_kp, total_skipped = 0, 0, 0
    all_errs, plan = [], []
    for key, fname in lectures:
        p = os.path.join(SRC_MD, fname)
        if not os.path.exists(p):
            print(f"[跳过] 尚未重跑：{fname}")
            continue
        text = open(p, encoding="utf-8").read()
        lines = text.splitlines()
        sc, skipped = build_sidecar(key, fname, lines, sub=sub)
        refs, errs, _ = check(fname, text, lines, sc)
        total_refs += len(refs)
        total_kp += len(sc["knowledge_points"])
        total_skipped += skipped
        all_errs += [f"{fname}: {e}" for e in errs]
        plan.append((fname, len(refs), len(sc["knowledge_points"]), skipped))

        if args.apply:
            os.makedirs(DST_MD, exist_ok=True)
            os.makedirs(DST_SC, exist_ok=True)
            shutil.copy2(p, os.path.join(DST_MD, fname))
            for r in refs:
                name = os.path.basename(r)
                src, dst = os.path.join(SRC_IMG, name), os.path.join(DST_IMG, name)
                if not os.path.exists(dst):
                    shutil.copy2(src, dst)
            with open(os.path.join(DST_SC, fname.replace(".md", ".memoria.yaml")),
                      "w", encoding="utf-8") as f:
                yaml.safe_dump(sc, f, allow_unicode=True, sort_keys=False, width=4096)

    print("=" * 74)
    for fname, nr, nk, ns in plan:
        print(f"  {fname:<40} 引用={nr:<4} KP={nk:<4} 空标题跳过={ns}")
    print("=" * 74)
    print(f"合计：md {len(plan)} 份，图片引用 {total_refs}，KP {total_kp}，"
          f"空标题跳过 {total_skipped}")
    print(f"模式：{'【已落位】' if args.apply else '【预演，未写入】'}")
    if all_errs:
        print(f"\n错误 {len(all_errs)}：")
        for e in all_errs[:30]:
            print("  ✗", e)
    else:
        print("自检错误：0")


if __name__ == "__main__":
    main()
