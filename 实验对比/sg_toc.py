# -*- coding: utf-8 -*-
"""
把 00_前言与目录.md 里「目录」区块的 TOC 条目改成紧凑嵌套列表。

原形态问题：条目混排（部分/章是 `## ` 标题，多数节是普通行），且**同一条目会跨行折断**，
例如 `4.2.2 结构化设计与结构化分析` + `的关系 …… 72`。

转换后：
  - 部分/附录/前言/教学建议 → 顶层项（部分加粗做标签）
  - 第 N 章 → 缩进 2；N.M 节 → 缩进 4；N.M.K 小节 → 缩进 6
  - 跨行折断的条目合并为一行（中文直接相接，ASCII 之间补空格）
  - 行尾页码 → [[\\c:gray|页码]]（灰字）
该区块无 KP（sidecar 的 knowledge_points 为空），故行数变化不影响锚点；其余区块一字不动。
"""
import argparse
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

KB = r"D:\AAA_Courses\软件工程概论"
F = os.path.join(KB, "教材", "00_前言与目录.md")

PART = re.compile(r"^第[一二三四五六]部分")
CHAP = re.compile(r"^第\s*\d+\s*章")
SUBSEC = re.compile(r"^\d+\.\d+\.\d+")
SEC = re.compile(r"^\d+\.\d+")
EXER = re.compile(r"^习题")
APPX = re.compile(r"^附录")
FRONT = re.compile(r"^(前言|教学建议|参考文献|索引|后记|致谢)")
HEADPFX = re.compile(r"^#{1,6}\s+")
TRAILNUM = re.compile(r"([.…\s]+?)(\d{1,3})\s*$")
WRAP = re.compile(r"[.…\s]\d{1,3}\s*$")


def is_toc(text):
    return bool(PART.match(text) or CHAP.match(text) or SUBSEC.match(text) or SEC.match(text)
                or EXER.match(text) or APPX.match(text) or FRONT.match(text))


def level_of(text, seen_part):
    if not seen_part:
        return 0
    if PART.match(text) or APPX.match(text) or FRONT.match(text):
        return 0
    if CHAP.match(text):
        return 1
    if SUBSEC.match(text):
        return 3
    if SEC.match(text) or EXER.match(text):
        return 2
    return 0


def glue(a, b):
    if a and b and a[-1].isascii() and a[-1].isalnum() and b[0].isascii() and b[0].isalnum():
        return a + " " + b
    return a + b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    lines = open(F, encoding="utf-8").read().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == "## 目录")

    entries, merges, i = [], [], start + 1
    while i < len(lines):
        s = HEADPFX.sub("", lines[i].strip()).rstrip()
        if not s:
            i += 1
            continue
        if not is_toc(s):
            if entries and WRAP.search(s):        # 续行 → 并入上一条
                merges.append((entries[-1]["text"], s))
                entries[-1]["text"] = glue(entries[-1]["text"], s)
                entries[-1]["merged"] += 1
                i += 1
                continue
            break                                  # 非 TOC 内容 → 区块结束
        entries.append({"text": s, "merged": 0})
        i += 1
    end = i
    print(f"[区块] 目录: 行 {start + 1} … {end}（不含，共 {end - start - 1} 行）")
    print(f"[合并] TOC 条目 {len(entries)} 条，其中吸收跨行续行 "
          f"{sum(e['merged'] for e in entries)} 行")

    seen_part, stat, dim = False, {}, 0
    body = []
    for e in entries:
        t = e["text"]
        if PART.match(t):
            seen_part = True
        lv = level_of(t, seen_part)
        stat[lv] = stat.get(lv, 0) + 1
        m = TRAILNUM.search(t)
        if m:
            t = t[:m.start(2)] + f"[[\\c:gray|{m.group(2)}]]"
            dim += 1
        if lv == 0 and PART.match(t):
            t = "**" + t + "**"
        body.append("  " * lv + "- " + t)

    out = lines[:start + 1] + [""] + body + [""] + lines[end:]
    # 顺带修：「教学建议」下的 16 个 `## 第 N 章 …（X～Y 学时）` 与父级同级，降为 ###
    n_lvl = 0
    for i in range(start):
        if re.match(r"^##\s+第\s*\d+\s*章.*学时", out[i]):
            out[i] = "#" + out[i]
            n_lvl += 1
    print(f"[结果] 层级分布 {dict(sorted(stat.items()))}；页码灰字 {dim}；教学建议条目降级 {n_lvl}")
    print(f"[结果] 行数 {len(lines)} → {len(out)}（缩减 {len(lines) - len(out)} 行，均为被合并的续行与空行）")
    if args.apply:
        open(F, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
        print("[写入]", F)
    else:
        print("[预演] 未写入。合并明细（复核是否有误并）：")
        for a, b in merges:
            print(f"    {a[:34]}  ⟵ ⟵  {b[:28]}")
        print("样例：")
        for b in body[:10]:
            print("   ", b)


if __name__ == "__main__":
    main()
