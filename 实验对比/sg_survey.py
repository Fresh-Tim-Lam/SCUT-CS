# -*- coding: utf-8 -*-
"""软工 教材 施工前体检：标题结构、既有标注用量、现有 sidecar 的 KP 与锚点质量。"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

KB = r"D:\AAA_Courses\软件工程概论"
MD = os.path.join(KB, "教材")
SC = os.path.join(KB, ".memoria", "sidecars", "教材")

HEAD = re.compile(r"^(#{1,4})\s+(.+?)\s*$")
BOLD = re.compile(r"\*\*[^*]+\*\*")
STYLE = re.compile(r"\[\[\\([a-z]+)(?::[^|\]]+)?\|")
WIKI = re.compile(r"\[\[(?!\\)([^\]]+)\]\]")
IMG = re.compile(r"!\[[^\]]*\]\(<?([^)>\s]+)>?\)")
TABLE = re.compile(r"^\|.*\|$")


def main():
    files = sorted(f for f in os.listdir(MD) if f.endswith(".md"))
    print(f"{'文件':<44}{'行':>6}{'字符':>8}{'H1':>4}{'H2':>4}{'H3':>4}{'粗体':>6}"
          f"{'样式':>6}{'链接':>6}{'图':>5}{'表行':>6}")
    print("=" * 104)
    tot = {"h2": 0, "h3": 0, "bold": 0, "style": 0, "wiki": 0, "img": 0}
    detail = {}
    for f in files:
        lines = open(os.path.join(MD, f), encoding="utf-8").read().splitlines()
        text = "\n".join(lines)
        hs = []
        for i, l in enumerate(lines):
            m = HEAD.match(l)
            if m:
                hs.append((len(m.group(1)), m.group(2), i + 1))
        n1 = sum(1 for h in hs if h[0] == 1)
        n2 = sum(1 for h in hs if h[0] == 2)
        n3 = sum(1 for h in hs if h[0] == 3)
        bold = len(BOLD.findall(text))
        style = len(STYLE.findall(text))
        wiki = len(WIKI.findall(text))
        img = len(IMG.findall(text))
        trow = sum(1 for l in lines if TABLE.match(l))
        print(f"{f:<44}{len(lines):>6}{len(text):>8}{n1:>4}{n2:>4}{n3:>4}{bold:>6}"
              f"{style:>6}{wiki:>6}{img:>5}{trow:>6}")
        tot["h2"] += n2
        tot["h3"] += n3
        tot["bold"] += bold
        tot["style"] += style
        tot["wiki"] += wiki
        tot["img"] += img
        detail[f] = hs
    print("=" * 104)
    print(f"合计 H2={tot['h2']} H3={tot['h3']} 粗体={tot['bold']} 样式命令={tot['style']} "
          f"知识点链接={tot['wiki']} 图片={tot['img']}")

    # 现有 sidecar 的 KP 与锚点
    print("\n--- 现有 sidecar ---")
    gpath = os.path.join(KB, ".memoria", "build", "graph.json")
    okmap = {}
    if os.path.exists(gpath):
        for n in json.load(open(gpath, encoding="utf-8")).get("nodes", []):
            okmap[n["id"]] = n.get("range_ok")
    for f in sorted(os.listdir(SC)) if os.path.isdir(SC) else []:
        if not f.endswith(".memoria.yaml"):
            continue
        import yaml
        d = yaml.safe_load(open(os.path.join(SC, f), encoding="utf-8")) or {}
        print(f"\n{f}  KP={len(d.get('knowledge_points') or [])}  "
              f"其它键={[k for k in d if k not in ('schema_version','file','knowledge_points')]}")
        for kp in (d.get("knowledge_points") or []):
            st, en = kp["range"]["start"], kp["range"]["end"]
            print(f"   id={kp['id']:<28} name={kp['name']:<22} "
                  f"start={st['line_hint']:>4} end={en['line_hint']:>4} "
                  f"end空={not en['snippet'].strip()} range_ok={okmap.get(kp['id'])}")

    # 各文件标题样例（前 6 个文件）
    print("\n--- 标题结构样例 ---")
    for f in files[:6]:
        print(f"\n{f}")
        for lv, t, ln in detail[f][:18]:
            print(f"   L{ln:<5}{'#' * lv} {t[:56]}")


if __name__ == "__main__":
    main()
