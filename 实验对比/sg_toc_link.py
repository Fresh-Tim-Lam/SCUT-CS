# -*- coding: utf-8 -*-
"""
把 00 的目录列表项变成可点击跳转：标题部分包成 [[kp-id|原显示文字]]（显示文字一字不改）。

匹配依据：TOC 条目的「编号 + 标题」与 KP 的 name（含编号）一致。
归一化：去掉全部空白、统一全半角、去掉行尾页码与省略号。
未命中的条目（章级、前言/附录/习题等非 KP）保持普通文本。
用法: python sg_toc_link.py [--apply]
"""
import argparse
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

F = r"D:\AAA_Courses\软件工程概论\教材\00_前言与目录.md"
ROSTER = r"D:\AAA_Courses\实验对比\sg_headings\kp_roster.json"
ITEM = re.compile(r"^(\s*- )(.+)$")
PAGETAIL = re.compile(r"\s*[.。…\s]*\[\[\\c:gray\|\d+\]\]\s*$")
FULL2HALF = str.maketrans("０１２３４５６７８９．", "0123456789.")
CHAPTER = re.compile(r"^第\s*(\d+)\s*章")
PART = re.compile(r"^第[一二三四五六]部分")
BOLD = re.compile(r"^\*\*(.+)\*\*$")
CHAPNUM = re.compile(r"^(\d+)\.(\d+)")


def norm(s):
    return re.sub(r"\s+", "", s).translate(FULL2HALF).strip()


def chapter_first_kp(roster):
    """章号 → 该章编号最小的 KP id（章条目的跳转目标）。"""
    best = {}
    for kp in roster["kps"]:
        m = CHAPNUM.match(kp["name"])
        if not m:
            continue
        c, s = int(m.group(1)), int(m.group(2))
        if c not in best or s < best[c][0]:
            best[c] = (s, kp["id"])
    return {c: v[1] for c, v in best.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    roster = json.load(open(ROSTER, encoding="utf-8"))
    by_name = {}
    for kp in roster["kps"]:
        by_name.setdefault(norm(kp["name"]), kp["id"])
    chap_kp = chapter_first_kp(roster)

    lines = open(F, encoding="utf-8").read().splitlines()
    out = list(lines)
    hit, miss, already, chap_hit, part_hit = 0, [], 0, 0, 0
    part_idx, part_done = None, True
    for i, l in enumerate(lines):
        m = ITEM.match(l)
        if not m:
            continue
        prefix, rest = m.group(1), m.group(2)
        if re.search(r"\[\[(?!\\)", rest):        # 已是可跳转条目 → 跳过（可重复运行）
            already += 1
            continue
        body = PAGETAIL.sub("", rest).rstrip()
        page = rest[len(body):]
        inner = BOLD.match(body)
        core = inner.group(1) if inner else body
        wrap = (lambda s: f"**{s}**") if inner else (lambda s: s)

        key = norm(core)
        kid = by_name.get(key)
        if not kid:                                  # 退化匹配：去掉编号后比标题
            t = re.sub(r"^\d+(\.\d+)*", "", key)
            if len(t) >= 4:
                kid = next((v for k, v in by_name.items()
                            if re.sub(r"^\d+(\.\d+)*", "", k) == t), None)
        which = ""
        if kid:
            hit += 1
            which = "kp"
        else:
            mc = CHAPTER.match(core)
            if mc and int(mc.group(1)) in chap_kp:   # 章条目 → 跳到该章第一节
                kid = chap_kp[int(mc.group(1))]
                chap_hit += 1
                which = "chap"
                if part_idx is not None and not part_done:   # 该章所属的「部分」也一并点亮
                    pb = PAGETAIL.sub("", out[part_idx][2:]).rstrip()
                    ppage = out[part_idx][2:][len(pb):]
                    pi = BOLD.match(pb)
                    pcore = pi.group(1) if pi else pb
                    pwrap = (lambda s: f"**{s}**") if pi else (lambda s: s)
                    out[part_idx] = out[part_idx][:2] + pwrap(f"[[{kid}|{pcore}]]") + ppage
                    part_hit += 1
                    part_done = True
        if which:
            out[i] = prefix + wrap(f"[[{kid}|{core}]]") + page
        else:
            miss.append(core)
        if PART.match(core):
            part_idx, part_done = i, False
    print(f"[结果] 列表项 {hit + len(miss) + already}："
          f"KP 跳转 {hit}，章跳转 {chap_hit}，部分跳转 {part_hit}，非 KP {len(miss)}")
    print(f"[非 KP 条目] {len(miss)} 条：{[x for x in miss]}")
    if args.apply:
        open(F, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
        print("[写入]", F)
    else:
        print("[预演] 未写入。命中样例：")
        n = 0
        for i, l in enumerate(lines):
            if ITEM.match(l) and out[i] != lines[i]:
                print("   ", out[i])
                n += 1
                if n >= 8:
                    break


if __name__ == "__main__":
    main()
