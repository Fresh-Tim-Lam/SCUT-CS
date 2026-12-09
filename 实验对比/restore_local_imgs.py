# -*- coding: utf-8 -*-
"""缺失图片的本地找回：把各知识库 md 引用但 .memoria/images 里没有的图片，
按**文件名精确匹配**（图片名是 MinerU 生成的 64 位十六进制 ID，不是内容哈希）
从 D:\\AAA_Courses 内的其它副本（暂存区 / 备份 / 其它库）补回。

默认只扫描；加 --apply 才写入。

用法:
  python restore_local_imgs.py                 # 扫描全部知识库
  python restore_local_imgs.py --kb 计算机图形学
  python restore_local_imgs.py --apply
"""
import argparse
import collections
import json
import os
import re
import shutil
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"D:\AAA_Courses"
KBS = ["数字通信原理", "现代操作系统", "计算机图形学", "计算机网路", "软件工程概论"]
PAT = re.compile(r"!\[[^\]]*\]\(<?([^)>\s]+)>?\)")
SKIP_DIRS = {"__pycache__", ".git"}


def build_index():
    """basename -> [path...]（全盘索引一次；各库 .memoria/images 也收，但排名最后）"""
    idx = collections.defaultdict(list)
    kb_imgs = {os.path.join(ROOT, k, ".memoria", "images") for k in KBS}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        is_kb_img = dirpath in kb_imgs
        for fn in filenames:
            idx[fn].append((is_kb_img, dirpath, os.path.join(dirpath, fn)))
    return idx


def scan(kb):
    """返回 (missing, per_file)；missing = [(md相对路径, 行号, 文件名)]"""
    root = os.path.join(ROOT, kb)
    img_dir = os.path.join(root, ".memoria", "images")
    have = set(os.listdir(img_dir)) if os.path.isdir(img_dir) else set()
    missing, per_file = [], collections.Counter()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if not d.startswith(".") and not d.endswith("_old")
                       and d != "__pycache__"]
        for fn in filenames:
            if not fn.lower().endswith(".md"):
                continue
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, root)
            with open(p, encoding="utf-8") as f:
                for i, ln in enumerate(f, 1):
                    for m in PAT.finditer(ln):
                        b = os.path.basename(m.group(1))
                        if b not in have:
                            missing.append((rel, i, b))
                            per_file[rel] += 1
    return missing, per_file


def registry_keys(kb):
    """读 .memoria/images/registry.json 的 refs 键（Memoria 自己维护的「已知图片」清单）。
    经验判据：不在该清单里的图片文件，会在下一次 Memoria 构建被清掉。"""
    p = os.path.join(ROOT, kb, ".memoria", "images", "registry.json")
    if not os.path.exists(p):
        return None, None
    try:
        with open(p, encoding="utf-8") as f:
            keys = set(json.load(f).get("refs", {}))
    except Exception:
        return None, p
    return keys, p


def main():
    ap = argparse.ArgumentParser(description="按文件名从库内副本找回缺失图片")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--kb", action="append", help="只处理指定知识库，可重复")
    a = ap.parse_args()
    kbs = a.kb or KBS

    idx = build_index()
    total_miss = total_hit = total_copy = 0
    for kb in kbs:
        keys, kpath = registry_keys(kb)
        missing, per_file = scan(kb)
        if not missing:
            at_risk = ""
            if keys is not None:
                img_dir = os.path.join(ROOT, kb, ".memoria", "images")
                on_disk = {f for f in os.listdir(img_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))}
                r = len(on_disk - keys)
                at_risk = f"；不在 registry 会被下次构建清掉 = {r}"
            print(f"{kb:<8} 缺失 0{at_risk}")
            continue
        uniq = collections.OrderedDict((b, None) for _, _, b in missing)
        hit, dead = {}, []
        for b in uniq:
            cands = idx.get(b) or []
            poss = sorted(cands, key=lambda c: (c[0], len(c[1])))
            if poss:
                hit[b] = poss[0][2]
            else:
                dead.append(b)
        total_miss += len(uniq)
        total_hit += len(hit)
        print(f"{kb:<8} 缺失引用 {len(missing)} 处 / 唯一 {len(uniq)} 张；"
              f"可找回 {len(hit)}，全盘无副本 {len(dead)}")
        if keys is not None:
            outside = sum(1 for b in uniq if b not in keys)
            ts = time.strftime("%m/%d %H:%M", time.localtime(os.path.getmtime(kpath)))
            print(f"    其中不在 registry.json 里的 = {outside} 张"
                  f"（registry 快照 {ts}；未收编进清单的图会被构建清掉）")
        for rel, n in per_file.most_common(5):
            print(f"    {rel}  {n} 处")
        if dead:
            print(f"    无副本示例：{dead[:3]}")
        if hit:
            srcs = collections.Counter(os.path.relpath(os.path.dirname(v), ROOT)
                                       for v in hit.values())
            print(f"    来源分布：{dict(srcs.most_common(4))}")
        if a.apply and hit:
            dst_dir = os.path.join(ROOT, kb, ".memoria", "images")
            os.makedirs(dst_dir, exist_ok=True)
            for b, src in hit.items():
                dst = os.path.join(dst_dir, b)
                if not os.path.exists(dst):
                    shutil.copy2(src, dst)
                    total_copy += 1
            print(f"    → 已补回 {total_copy} 张")

    print(f"\n合计：唯一缺失 {total_miss}，可找回 {total_hit}，"
          f"{'已写入 ' + str(total_copy) if a.apply else '预演未写入'}")


if __name__ == "__main__":
    main()
