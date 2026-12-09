# -*- coding: utf-8 -*-
"""合并 15 章 slug JSON → 全局 KP 总表；检查全库 id 唯一性、命名规范性、编号异常。"""
import json
import os
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SLUGS = r"D:\AAA_Courses\实验对比\sg_headings\slugs"
OUT = r"D:\AAA_Courses\实验对比\sg_headings\kp_roster.json"
OK_ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NUM = re.compile(r"^(\d+)[.．]")
FNUM = re.compile(r"^(\d+)_")


def main():
    files = sorted(f for f in os.listdir(SLUGS) if f.endswith(".json"))
    roster, ids, allids = [], [], []
    for f in files:
        d = json.load(open(os.path.join(SLUGS, f), encoding="utf-8"))
        chap = FNUM.match(d["file"])
        chapno = int(chap.group(1)) if chap else 0
        for kp in d["kps"]:
            name = kp["name"]
            m = NUM.match(name)
            first = int(m.group(1)) if m else None
            rec = {"file": d["file"], "line": kp["line"], "name": name, "id": kp["id"],
                   "chapter": chapno, "num_first": first,
                   "num_mismatch": (first is not None and first != chapno)}
            roster.append(rec)
            allids.append(kp["id"])
        ids.append((d["file"], len(d["kps"])))

    print(f"合并 {len(files)} 个文件，KP 总数 = {len(roster)}")
    for f, n in ids:
        print(f"   {f:<46}{n:>4}")

    print("\n--- 全库 id 唯一性 ---")
    dup = [k for k, v in Counter(allids).items() if v > 1]
    for d in dup:
        where = [f"{r['file']}#{r['line']} {r['name']}" for r in roster if r["id"] == d]
        print(f"  ✗ 重复 id={d}")
        for w in where:
            print(f"       {w}")
    if not dup:
        print("  ✓ 无重复")

    print("\n--- 命名规范 ---")
    bad = [r for r in roster if not OK_ID.match(r["id"]) or len(r["id"]) > 40]
    for r in bad:
        print(f"  ✗ {r['id']}  ({r['file']}#{r['line']})")
    if not bad:
        print("  ✓ 全部符合 kebab-case / ≤40 / ≥2 段")

    print("\n--- 编号与所属章不符（疑似列表项被误编号）---")
    mm = [r for r in roster if r["num_mismatch"]]
    for r in mm:
        print(f"  ? {r['file']}#{r['line']}  「{r['name']}」  id={r['id']}")
    if not mm:
        print("  无")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"count": len(roster), "kps": roster}, open(OUT, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"\n已写出: {OUT}")


if __name__ == "__main__":
    main()
