# -*- coding: utf-8 -*-
"""
课件 md 落位：生成 KP sidecar + 一致性自检 + 落位到 ppt/ 与 .memoria/。

默认只做「预演」（生成 sidecar 到暂存区并自检，不写入知识库）；
加 --apply 才真正写入 ppt/、.memoria/images/、.memoria/sidecars/ppt/。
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
STAGE = r"D:\AAA_Courses\实验对比\图形学_ppt_stage"
SRC_MD = os.path.join(STAGE, "md")
SRC_IMG = os.path.join(STAGE, "images")

DST_MD = os.path.join(KB, "ppt")
DST_IMG = os.path.join(KB, ".memoria", "images")
DST_SC = os.path.join(KB, ".memoria", "sidecars", "ppt")
SC_STAGE = os.path.join(STAGE, "sidecars")

LECTURES = [
    ("l1", "01_第一讲_从像素到虚拟世界.md"),
    ("l2", "02_第二讲_图形学的数学基础.md"),
    ("l4", "04_第四讲_变换、相机与投影.md"),
    ("l5", "05_第五讲_光栅化、采样与抗锯齿.md"),
    ("sc", "线段与多边形扫描转换.md"),
]

IMG_REF = re.compile(r"!\[[^\]]*\]\(<?([^)>\s]+)>?\)")


def slug(text):
    s = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text, flags=re.UNICODE)
    s = re.sub(r"-{2,}", "-", s).strip("-")
    return s[:36].strip("-") or "kp"


def build_sidecar(key, fname, lines):
    """按 ## 标题切分知识点，range 以行号 + snippet 双重锚定。

    range.end 的 snippet 必须满足「在全文中的首次出现行号 >= 本 KP 起始行号」，
    否则解析器按首次出现定位时会把它定位到更早的同名短句上，报 end_before_start
    （短文本行如「光栅化」在幻灯片里会反复出现）。
    """
    heads = [i for i, l in enumerate(lines) if l.startswith("## ")]
    first_occ = {}
    for i, l in enumerate(lines):
        first_occ.setdefault(l, i)

    kps = []
    seen = {}
    for n, hi in enumerate(heads):
        nxt = heads[n + 1] if n + 1 < len(heads) else len(lines)
        name = lines[hi][3:].strip()
        body = [i for i in range(hi + 1, nxt) if lines[i].strip()]

        end_idx = None
        for i in reversed(body):                      # 优先：末行且首次出现不早于起始
            if not lines[i].startswith("![") and first_occ[lines[i]] >= hi:
                end_idx = i
                break
        if end_idx is None:                           # 退一步：允许末行是图片引用
            for i in reversed(body):
                if first_occ[lines[i]] >= hi:
                    end_idx = i
                    break
        if end_idx is None:                           # 兜底：落在标题行
            end_idx = hi if first_occ[lines[hi]] == hi else (body[-1] if body else hi)

        base = f"ppt-{key}-{len(kps) + 1:02d}-{slug(name)}"
        seen[base] = seen.get(base, 0) + 1
        kp_id = base if seen[base] == 1 else f"{base}-{seen[base]}"

        kps.append({
            "id": kp_id,
            "name": name,
            "range": {
                "start": {"snippet": lines[hi], "line_hint": hi + 1},
                "end": {"snippet": lines[end_idx], "line_hint": end_idx + 1},
            },
        })
    return {
        "schema_version": 1,
        "file": f"ppt/{fname}",
        "knowledge_points": kps,
    }


def check_md(fname, text, lines, sidecar, kb_images):
    errs, warns = [], []
    refs = IMG_REF.findall(text)
    dup = [r for r in set(refs) if refs.count(r) > 1]
    if dup:
        errs.append(f"存在重复引用（同一裁切图被两处引用）：{dup[:3]}")
    missing = [r for r in refs if not os.path.exists(os.path.join(SRC_IMG, os.path.basename(r)))
               and not os.path.exists(os.path.join(kb_images, os.path.basename(r)))]
    if missing:
        errs.append(f"图片引用缺失 {len(missing)} 个，例：{missing[:3]}")
    if any(".." in r for r in refs):
        errs.append("存在含 '..' 的图片引用")
    for bad, label in (("<!--", "HTML 注释"), ("<details", "<details> 标签"),
                       ("<table", "<table> 标签"), ("<|", "<|token|> 泄漏")):
        if bad in text:
            errs.append(f"残留 {label}")
    if re.search(r"<[a-zA-Z/][^>]{0,40}>", text):
        warns.append("疑似残余 HTML 标签")

    # sidecar 锚点自检：snippet 可精确匹配、行号一致，且满足解析器的定位不变量
    first_occ = {}
    for i, l in enumerate(lines):
        first_occ.setdefault(l, i)
    for kp in sidecar["knowledge_points"]:
        st, en = kp["range"]["start"], kp["range"]["end"]
        for edge, d in (("start", st), ("end", en)):
            sn, lh = d["snippet"], d["line_hint"]
            if sn not in first_occ:
                errs.append(f"[{kp['id']}] range.{edge} snippet 无法精确匹配：{sn[:40]}")
            elif not (1 <= lh <= len(lines)) or lines[lh - 1] != sn:
                errs.append(f"[{kp['id']}] range.{edge} line_hint={lh} 与正文不符")
        if not en["snippet"].strip():
            errs.append(f"[{kp['id']}] range.end 为空行")
        hi = st["line_hint"] - 1
        if first_occ.get(st["snippet"], 10 ** 9) > hi:
            errs.append(f"[{kp['id']}] start 首次出现行({first_occ[st['snippet']] + 1})"
                        f"晚于本 KP 起始行({hi + 1})")
        if first_occ.get(en["snippet"], -1) < hi:
            errs.append(f"[{kp['id']}] end 首次出现行({first_occ[en['snippet']] + 1})"
                        f"早于起始行({hi + 1})，解析器会报 end_before_start：{en['snippet'][:30]}")
    return refs, missing, errs, warns


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sync_image(src_dir, dst_dir, name):
    """按内容哈希同步：同名但内容不同则覆盖（修正重跑后的裁切结果）。"""
    src = os.path.join(src_dir, name)
    dst = os.path.join(dst_dir, name)
    if os.path.exists(dst):
        if os.path.getsize(dst) == os.path.getsize(src) and sha256(dst) == sha256(src):
            return "same"
        shutil.copy2(src, dst)
        return "updated"
    shutil.copy2(src, dst)
    return "added"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="真正写入知识库")
    args = ap.parse_args()

    os.makedirs(SC_STAGE, exist_ok=True)
    total_refs = total_imgs = total_kp = 0
    all_errs, all_warns = [], []
    plan = []
    img_stat = {}
    R_ALL = []

    for key, fname in LECTURES:
        with open(os.path.join(SRC_MD, fname), encoding="utf-8") as f:
            text = f.read()
        lines = text.splitlines()
        sidecar = build_sidecar(key, fname, lines)
        refs, missing, errs, warns = check_md(fname, text, lines, sidecar, DST_IMG)

        with open(os.path.join(SC_STAGE, fname.replace(".md", ".memoria.yaml")),
                  "w", encoding="utf-8") as f:
            yaml.safe_dump(sidecar, f, allow_unicode=True, sort_keys=False, width=4096)

        total_refs += len(refs)
        total_kp += len(sidecar["knowledge_points"])
        R_ALL += refs
        all_errs += [f"{fname}: {e}" for e in errs]
        all_warns += [f"{fname}: {w}" for w in warns]
        plan.append((fname, len(refs), len(sidecar["knowledge_points"])))

        if args.apply:
            os.makedirs(DST_MD, exist_ok=True)
            shutil.copy2(os.path.join(SRC_MD, fname), os.path.join(DST_MD, fname))
            for r in refs:
                stat = sync_image(SRC_IMG, DST_IMG, os.path.basename(r))
                img_stat[stat] = img_stat.get(stat, 0) + 1
            os.makedirs(DST_SC, exist_ok=True)
            shutil.copy2(os.path.join(SC_STAGE, fname.replace(".md", ".memoria.yaml")),
                         os.path.join(DST_SC, fname.replace(".md", ".memoria.yaml")))

    total_imgs = len(os.listdir(SRC_IMG))
    stage_files = set(os.listdir(SRC_IMG))
    orphans = stage_files - set(os.path.basename(r) for r in R_ALL)
    if orphans:
        # 暂存区残留（如重跑前旧编号产物）不会被落位，仅提示，不影响知识库
        all_warns.append(f"暂存区未被引用的残留图片 {len(orphans)} 个（未落位）："
                         f"{sorted(orphans)[:3]}")
    print("=" * 78)
    for fname, nrefs, nkp in plan:
        print(f"  {fname:<42} 引用={nrefs:<4} KP={nkp}")
    print("=" * 78)
    print(f"合计：md {len(plan)} 份，图片引用 {total_refs}，"
          f"暂存图片文件 {total_imgs}，KP {total_kp}")
    print(f"模式：{'【已落位】' if args.apply else '【预演，未写入】'}")
    if img_stat:
        print(f"图片同步：新增 {img_stat.get('added', 0)}，"
              f"内容更新 {img_stat.get('updated', 0)}，已一致 {img_stat.get('same', 0)}")
    if all_errs:
        print(f"\n错误 {len(all_errs)}：")
        for e in all_errs[:40]:
            print("  ✗", e)
    else:
        print("\n自检错误：0")
    if all_warns:
        print(f"\n提示 {len(all_warns)}：")
        for w in all_warns[:15]:
            print("  !", w)
    print("\n输出：")
    print(f"  md      -> {DST_MD}")
    print(f"  图片    -> {DST_IMG}")
    print(f"  sidecar -> {DST_SC}")


if __name__ == "__main__":
    main()
