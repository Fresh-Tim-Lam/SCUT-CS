# -*- coding: utf-8 -*-
"""
教材 sidecar 生成 / 锚点重定位。

规则（对齐既有 教材/01 约定）：
  - KP = 知识性 `##` 小节（`##` 与 `###` 同级都建 KP）；排除 小结/注释/建议阅读/习题/参考文献等元章节
  - id   = 编号派生（2.3.1 → 2-3-1；第 12 章 → 第12章；附录 D → 附录D）+ 中文名
  - name = 标题原文（与正文标题严格一致，kb-spec §2）
  - range = 该标题行 → 下一个标题的前一行；`目录` 例外，覆盖到文件末尾
  - range.end 的 snippet 必须「首次出现行号 >= 起始行号」，否则解析器会报 end_before_start
默认只打印清单；加 --apply 才写入。
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ocr_deps"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import yaml

KB = r"D:\AAA_Courses\计算机图形学"
MD_DIR = os.path.join(KB, "教材")
SC_DIR = os.path.join(KB, ".memoria", "sidecars", "教材")

HEAD = re.compile(r"^(#{2,3})\s+(.+?)\s*$")
NUM = re.compile(r"^(\d+(?:\.\d+)*)\s*(.*)$")
META = re.compile(r"^(小结|注释|建议阅读|习题|参考文献|索引|致谢|前言)")
TOC = re.compile(r"^目\s*录$")


def slug(text):
    s = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text, flags=re.UNICODE)
    return re.sub(r"-{2,}", "-", s).strip("-") or "kp"


def norm(text):
    return re.sub(r"\s+", "", text)


def make_id(heading):
    m = NUM.match(heading)
    if m:
        return f"{m.group(1).replace('.', '-')}-{slug(m.group(2))}"
    h = norm(heading)
    m = re.match(r"^第(\d+)章(.*)$", h)
    if m:
        return f"第{m.group(1)}章-{slug(m.group(2))}"
    m = re.match(r"^附录([A-Za-z])(.*)$", h)
    if m:
        return f"附录{m.group(1)}-{slug(m.group(2))}"
    return slug(h)


def parse_headings(lines):
    out = []
    for i, l in enumerate(lines):
        m = HEAD.match(l)
        if m:
            out.append((i, m.group(2)))
    return out


def anchor(lines, heads, k, first_occ):
    """第 k 个标题的 range：[标题行, 区间内「首次出现不早于起始行」的末行]。"""
    hi = heads[k][0]
    is_toc = bool(TOC.match(heads[k][1]))
    nxt = len(lines) if (is_toc or k + 1 >= len(heads)) else heads[k + 1][0]
    body = [i for i in range(hi + 1, nxt) if lines[i].strip()]
    end = None
    for i in reversed(body):
        if first_occ[lines[i]] >= hi:
            end = i
            break
    if end is None:
        end = body[-1] if body else hi
    return hi, end


def build(md_name, lines, heads, keep_names=None):
    first_occ = {}
    for i, l in enumerate(lines):
        first_occ.setdefault(l, i)

    if keep_names is None:
        chosen = [k for k, (_, h) in enumerate(heads) if not META.match(h)]
        dropped = []
    else:
        chosen, dropped = [], []
        for name in keep_names:
            hit = [k for k, (_, h) in enumerate(heads) if norm(h) == norm(name)]
            if hit:
                chosen.append(hit[0])
            else:
                dropped.append(name)

    kps, seen = [], {}
    for k in chosen:
        _, heading = heads[k]
        hi, end = anchor(lines, heads, k, first_occ)
        base = make_id(heading)
        seen[base] = seen.get(base, 0) + 1
        kp_id = base if seen[base] == 1 else f"{base}-{seen[base]}"
        kps.append({
            "id": kp_id,
            "name": heading,
            "range": {
                "start": {"snippet": lines[hi], "line_hint": hi + 1},
                "end": {"snippet": lines[end], "line_hint": end + 1},
            },
        })
    return {"schema_version": 1, "file": f"教材/{md_name}",
            "knowledge_points": kps}, dropped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    os.makedirs(SC_DIR, exist_ok=True)

    total, all_bad = 0, []
    thin_total = [0]
    for md_name in sorted(f for f in os.listdir(MD_DIR) if f.endswith(".md")):
        lines = open(os.path.join(MD_DIR, md_name), encoding="utf-8").read().splitlines()
        heads = parse_headings(lines)
        if not heads:
            print(f"{md_name}: 无 ## 标题，跳过")
            continue

        sc_path = os.path.join(SC_DIR, md_name.replace(".md", ".memoria.yaml"))
        if os.path.exists(sc_path):
            old = yaml.safe_load(open(sc_path, encoding="utf-8")) or {}
            keep = [kp["name"] for kp in old.get("knowledge_points", [])]
            sc, dropped = build(md_name, lines, heads, keep_names=keep)
            mode = "重定位"
        else:
            sc, dropped = build(md_name, lines, heads)
            mode = "新建"

        # 锚点不变量自检
        first_occ = {}
        for i, l in enumerate(lines):
            first_occ.setdefault(l, i)
        bad = []
        for kp in sc["knowledge_points"]:
            hi = kp["range"]["start"]["line_hint"] - 1
            for edge in ("start", "end"):
                sn = kp["range"][edge]["snippet"]
                if sn not in first_occ:
                    bad.append(f"{kp['id']}.{edge} 无法匹配")
                elif not lines[kp["range"][edge]["line_hint"] - 1] == sn:
                    bad.append(f"{kp['id']}.{edge} 行号不符")
            if first_occ.get(kp["range"]["end"]["snippet"], -1) < hi:
                bad.append(f"{kp['id']} end_before_start")
        all_bad += bad

        n = len(sc["knowledge_points"])
        total += n
        # 粒度统计：正文不足 3 行的「薄 KP」（kb-spec §2 允许与相邻合并）
        thin = 0
        for kp in sc["knowledge_points"]:
            a = kp["range"]["start"]["line_hint"]
            b = kp["range"]["end"]["line_hint"]
            body = [i for i in range(a, b) if lines[i].strip()]
            if len(body) < 3:
                thin += 1
        thin_total[0] += thin
        excluded = [h for _, h in heads if META.match(h)]
        print(f"[{mode}] {md_name:<32} 标题={len(heads):<3} KP={n:<3} "
              f"薄KP={thin:<3} 排除元章节={len(excluded)} 未匹配={len(dropped)}"
              + (f" {dropped}" if dropped else ""))
        for kp in sc["knowledge_points"][:2]:
            print(f"        id={kp['id']:<34} L{kp['range']['start']['line_hint']}"
                  f"-{kp['range']['end']['line_hint']}")

        if args.apply:
            with open(sc_path, "w", encoding="utf-8") as f:
                yaml.safe_dump(sc, f, allow_unicode=True, sort_keys=False, width=4096)

    print(f"\n合计 KP={total}   薄KP(<3行)={thin_total[0]}   锚点异常={len(all_bad)}"
          f"   模式={'【已写入】' if args.apply else '【清单，未写入】'}")
    for b in all_bad[:10]:
        print("  ✗", b)


if __name__ == "__main__":
    main()
