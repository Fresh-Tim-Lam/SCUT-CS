# -*- coding: utf-8 -*-
"""
软工 教材 施工自检（对齐 kb-spec §7.4 + preview-formats §4.2）。

检查项：
  1) range 锚点：start/end snippet 能在正文精确匹配、行号一致、end 非空行
  2) 定位不变量：end 的首次出现行号 >= start 行号（否则解析器报 end_before_start）
  3) name 与正文标题一致（`## `/`### ` + name 存在）
  4) 所有 [[id]] 的目标能在全局 KP 总表中找到（或明确记录为虚链）
  5) 字样式命令合法：命令名在白名单内、`]]` 按行内首个收尾、命令内部不嵌套字样式命令
  6) 行数未变（与备份对比）
用法: python sg_check.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ocr_deps"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import yaml

KB = r"D:\AAA_Courses\软件工程概论"
MD = os.path.join(KB, "教材")
SC = os.path.join(KB, ".memoria", "sidecars", "教材")
BACKUP = r"D:\AAA_Courses\实验对比\sg_backup"
ROSTER = r"D:\AAA_Courses\实验对比\sg_headings\kp_roster.json"

STYLE_OK = re.compile(r"^\[\[\\(h|h:[a-zA-Z#0-9]+|h:[a-zA-Z#0-9]+:[a-zA-Z#0-9]+|c:[a-zA-Z#0-9]+|"
                      r"s:[0-9a-zA-Z.]+|b|i|u|sup|sub)\|")
LINK = re.compile(r"\[\[(?!\\)([^\]|#]+)(?:#[^\]]*)?(?:\|[^\]]*)?\]\]")


def main():
    roster = json.load(open(ROSTER, encoding="utf-8"))
    all_ids = set(kp["id"] for kp in roster["kps"])

    tot_kp = tot_link = 0
    errs, warns, dangling = [], [], set()
    for f in sorted(x for x in os.listdir(MD) if x.endswith(".md")):
        lines = open(os.path.join(MD, f), encoding="utf-8").read().splitlines()
        scp = os.path.join(SC, f.replace(".md", ".memoria.yaml"))
        if not os.path.exists(scp):
            warns.append(f"{f}: 无 sidecar（未施工）")
            continue
        sc = yaml.safe_load(open(scp, encoding="utf-8")) or {}
        kps = sc.get("knowledge_points") or []
        tot_kp += len(kps)
        bk = os.path.join(BACKUP, f)
        # 行数不变量只对「有 KP」的文件成立：无 KP 就没有锚点，行数可变（如 00 的目录转列表）
        if kps and os.path.exists(bk):
            n0 = len(open(bk, encoding="utf-8").read().splitlines())
            if n0 != len(lines):
                errs.append(f"{f}: 行数变化 {n0} → {len(lines)}（锚点会整体偏移！）")

        first_occ = {}
        for i, l in enumerate(lines):
            first_occ.setdefault(l, i)
        heads = set(l for l in lines if l.startswith("#"))
        for kp in kps:
            st, en = kp["range"]["start"], kp["range"]["end"]
            for edge, d in (("start", st), ("end", en)):
                sn, lh = d["snippet"], d["line_hint"]
                if sn not in first_occ:
                    errs.append(f"[{f}][{kp['id']}] {edge} snippet 无法精确匹配: {sn[:40]}")
                    continue
                if not (1 <= lh <= len(lines)) or lines[lh - 1] != sn:
                    errs.append(f"[{f}][{kp['id']}] {edge} line_hint={lh} 与正文不符")
            if not en["snippet"].strip():
                errs.append(f"[{f}][{kp['id']}] end 为空行")
            hi = st["line_hint"] - 1
            if first_occ.get(en["snippet"], -1) < hi:
                errs.append(f"[{f}][{kp['id']}] end 首次出现早于起始行 → end_before_start")
            if ("## " + kp["name"]) not in heads and ("### " + kp["name"]) not in heads:
                warns.append(f"[{f}][{kp['id']}] name 未找到对应标题: {kp['name'][:30]}")

        for i, l in enumerate(lines, 1):
            for m in LINK.finditer(l):
                tot_link += 1
                tgt = m.group(1).strip()
                if tgt not in all_ids:
                    dangling.add(tgt)
            for m in re.finditer(r"\[\[\\", l):
                seg = l[m.start():]
                if not STYLE_OK.match(seg):
                    errs.append(f"{f}:{i} 非法字样式命令: {seg[:30]}")
                inner = seg[seg.find("|") + 1:]
                if re.search(r"\[\[\\(h|c|s|b|i|u|sup|sub)", inner.split("]]")[0]):
                    errs.append(f"{f}:{i} 字样式命令内部嵌套了样式命令: {seg[:40]}")

    print(f"KP 总数={tot_kp}  知识点链接总数={tot_link}")
    print(f"错误 {len(errs)}")
    for e in errs[:25]:
        print("  ✗", e)
    print(f"提示 {len(warns)}")
    for w in warns[:12]:
        print("  !", w)
    if dangling:
        print(f"未在总表中找到的链接目标 {len(dangling)}: {sorted(dangling)[:10]}")


if __name__ == "__main__":
    main()
