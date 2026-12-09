# -*- coding: utf-8 -*-
"""
软工 教材 知识图谱施工引擎。

一次完成四件事（都保持**行数不变**，故先算边界、后写内容、最后生成 sidecar 锚点）：
  1) 标题层级还原：被 PDF 转换压平到 ## 的层级按编号重新展开
       # 章标题 → 1   节 N.M → 2   小节 N.M.K → 3   列表项 N. → 4   细节项 (N) → 5
  2) 跨章链接：把正文中首次出现的其他 KP 名标注为 [[id|原词]]（文字一字不改）
  3) 字体样式：定义术语加粗、警示/结论类要点高亮（复合嵌套按 preview-formats §4.2 合法写法）
  4) 生成 sidecar：KP id/name/range（end 锚点满足「首次出现行号 ≥ 起始行」且非空行）

用法：
  python sg_build.py --file 01_第1章_软件与软件工程的概念.md --apply
  python sg_build.py --all --apply
"""
import argparse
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
ROSTER = r"D:\AAA_Courses\实验对比\sg_headings\kp_roster.json"

HEAD = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
SUB = re.compile(r"^(\d+)\.(\d+)\.(\d+)\s*\S")     # 小节（容忍编号后缺空格，如 9.1.1程序设计语言的性能）
SEC = re.compile(r"^(\d+)\.(\d+)\s+\S")
ITEM = re.compile(r"^(\d+)\.\s*\S")
PAREN = re.compile(r"^[（(](\d+)[）)]\s*\S")
META = re.compile(r"^(小结|注释|建议阅读|习题|参考文献|前言|目录|教学建议|内容简介|序言|致谢)")
TOC_TAIL = re.compile(r"\s\d{1,3}\s*$")
PART = re.compile(r"^(PART|第\s*\d+\s*章\s*$)")
NUMHEAD = re.compile(r"^\d+(\.\d+)*\s+")
IMGREF = re.compile(r"!\[[^\]]*\]\([^)]*\)")
WIKI = re.compile(r"\[\[[^\]]*\]\]")
MATH = re.compile(r"\$[^$]*\$")
CODE = re.compile(r"`[^`]*`")
C_YELLOW = re.compile(r"\[\[\\c:yellow\|")

STYLE_LIMIT_PER_KP = 8          # 每个 KP 的样式写入上限（防噪）
LINK_LIMIT_CROSS = 3            # 每个 KP 的跨章链接上限
LINK_MIN_SAME = 3               # 同章链接的最小术语长度
LINK_MIN_CROSS = 5              # 跨章链接的最小术语长度

# 定义句标志（其前的短语视为被定义术语）
DEF_MARK = re.compile(r"^(.{{2,12}}?)(是指|指的是|定义为|称为|叫做)")
DEF_BAD = re.compile(r"[，。；：、（）()「」“”\"'的]")
# 需高亮的警示/结论类行首
WARN_LEAD = ("注意", "警告", "切记", "禁止", "避免", "不能")
KEY_LEAD = ("要点", "结论", "关键", "原则", "必须", "应当", "应该", "建议", "提示", "说明")
# 需高亮的风险/易错点触发词
RISK_MARK = re.compile(r"(需要注意的是|特别要注意|容易出错|常见的误区|局限性|不足之处|存在的风险)")
# 结论/总结性行首
CONC_LEAD = ("因此", "所以", "总之", "综上", "可见", "这说明", "这表明", "由此可见", "结论是")
# 书名 / 标准号
BOOK = re.compile(r"《[^》]{2,40}》")
STANDARD = re.compile(r"\b(?:GB/T|GB|ISO/IEC|ISO|IEEE Std|IEEE)\s?[\d.\-—]{3,20}\b")
SPLIT_SEP = ("的", "及", "和", "与", "、")
STRIP_TAIL = ("概述", "简介", "概念", "及其子特性")


def core_term(name):
    """从 KP 名里取核心术语，用于正文首次出现处加粗。"""
    t = NUMHEAD.sub("", name).strip()
    for sep in SPLIT_SEP:
        if sep in t:
            head = t.split(sep)[0]
            if len(head) >= 2:
                t = head
                break
    for tail in STRIP_TAIL:
        if t.endswith(tail) and len(t) > len(tail) + 1:
            t = t[: -len(tail)]
    return t.strip()


def load_roster():
    d = json.load(open(ROSTER, encoding="utf-8"))
    by_file = {}
    for kp in d["kps"]:
        by_file.setdefault(kp["file"], []).append(kp)
    # 术语表：去掉编号前缀后的名称 → (id, file)
    terms = []
    for kp in d["kps"]:
        term = NUMHEAD.sub("", kp["name"]).strip()
        if len(term) >= LINK_MIN_SAME:
            terms.append({"term": term, "id": kp["id"], "file": kp["file"]})
    terms.sort(key=lambda t: -len(t["term"]))
    return by_file, terms


def heading_level(text, cur, h1texts, chapter_hint=""):
    """返回建议级别；返回 None 表示无法判定（保持原级别）。"""
    if cur == 1:
        return 1
    if TOC_TAIL.search(text) and SEC.match(text):
        return 2
    if META.match(text):
        return 2
    if SUB.match(text):
        return 3
    if SEC.match(text):
        return 2
    if PAREN.match(text):
        return 5
    if ITEM.match(text):
        return 4
    if PART.match(text):
        return 1
    if text in h1texts:
        return 1
    if chapter_hint and text.replace(" ", "") == chapter_hint.replace(" ", ""):
        return 1            # 章名被转换压到 ## 上 → 还原为章标题
    return None


def protected_spans(line):
    spans = []
    for rx in (IMGREF, WIKI, MATH, CODE):
        for m in rx.finditer(line):
            spans.append((m.start(), m.end()))
    return spans


def overlaps(a, b):
    return not (a[1] <= b[0] or b[1] <= a[0])


def build_file(fname, by_file, terms, apply=False):
    path = os.path.join(MD, fname)
    lines = open(path, encoding="utf-8").read().splitlines()
    # 统一已有字色命令 → 底色高亮
    lines = [C_YELLOW.sub(lambda m: "[[\\h|", l) for l in lines]

    # ---------- 1) 标题层级还原 ----------
    h1texts = set()
    for l in lines:
        m = HEAD.match(l)
        if m and len(m.group(1)) == 1:
            h1texts.add(m.group(2))
    heads = []                       # (行索引, 级别, 文本)
    out = list(lines)
    # 从文件名推导章名（06_第6章_面向对象分析.md → 面向对象分析），用于还原被压平的章标题
    chap_hint = re.sub(r"^\d+_第\d+章_?", "", fname).replace(".md", "").strip()
    for i, l in enumerate(lines):
        m = HEAD.match(l)
        if not m:
            continue
        cur = len(m.group(1))
        lvl = heading_level(m.group(2), cur, h1texts, chap_hint)
        kind = "keep" if lvl is None else ""
        if lvl is None:
            lvl = cur
        # 编号后补一个空格（仅当编号后紧跟非空白且非点号时，避免 "1.1 " 被误改为 "1 .1 "）
        htext = re.sub(r"^(\d+(?:\.\d+)*)([^\s\d.])", r"\1 \2", m.group(2))
        out[i] = "#" * lvl + " " + htext
        heads.append((i, lvl, htext, kind))

    # ---------- 2) KP 边界（层级 2/3 且非元章节、非目录条目）----------
    kp_rows = {r["line"]: r for r in by_file.get(fname, [])}
    kp_idx = []
    for i, lvl, text, _ in heads:
        if i + 1 in kp_rows and lvl in (2, 3):
            kp_idx.append(i)
    bounds = []
    for n, hi in enumerate(kp_idx):
        nxt = kp_idx[n + 1] if n + 1 < len(kp_idx) else len(lines)
        bounds.append((hi, nxt))

    # ---------- 3) 跨章链接 ----------
    own_ids = set(kp_rows[i + 1]["id"] for i in kp_idx)
    link_stats = {"same": 0, "cross": 0, "kp_with_link": 0}
    for hi, nxt in bounds:
        own_name = NUMHEAD.sub("", kp_rows[hi + 1]["name"]).strip()
        body = list(range(hi + 1, nxt))
        consumed = {i: [] for i in body}
        used = set()
        same_cnt = cross_cnt = 0
        for t in terms:
            if t["id"] in own_ids and t["file"] == fname and t["id"] == kp_rows[hi + 1]["id"]:
                continue
            is_same = t["file"] == fname
            need = LINK_MIN_SAME if is_same else LINK_MIN_CROSS
            if len(t["term"]) < need or t["term"] == own_name:
                continue
            if own_name and t["term"] in own_name:
                continue
            if t["id"] in used:
                continue
            if not is_same and cross_cnt >= LINK_LIMIT_CROSS:
                continue
            pat = re.compile(re.escape(t["term"]))
            hit = None
            for i in body:
                if out[i].startswith("#"):
                    continue
                prot = protected_spans(out[i]) + consumed[i]
                for m in pat.finditer(out[i]):
                    if any(overlaps(m.span(), s) for s in prot):
                        continue
                    hit = (i, m)
                    break
                if hit:
                    break
            if not hit:
                continue
            i, m = hit
            a, b = m.span()
            out[i] = out[i][:a] + f"[[{t['id']}|{t['term']}]]" + out[i][b:]
            consumed[i].append((a, a + len(f"[[{t['id']}|{t['term']}]]")))
            used.add(t["id"])
            if is_same:
                same_cnt += 1
                link_stats["same"] += 1
            else:
                cross_cnt += 1
                link_stats["cross"] += 1
        if used:
            link_stats["kp_with_link"] += 1

    # ---------- 4) 字体样式 ----------
    style_stats = {"term": 0, "def": 0, "warn": 0, "key": 0, "risk": 0, "book": 0, "conc": 0}
    for hi, nxt in bounds:
        n_style = 0
        core = core_term(kp_rows[hi + 1]["name"])
        core_done = False
        for i in range(hi + 1, nxt):
            if n_style >= STYLE_LIMIT_PER_KP:
                break
            raw = out[i]
            if not raw.strip() or raw.startswith(("#", "!", "|", "```", "$$", ">", "    ")):
                continue
            stripped = raw.lstrip("-•* ").lstrip()
            pre = raw[:len(raw) - len(stripped)]
            # A) 本 KP 核心术语首次出现 → 加粗（最高优先级，最能体现"这节在讲什么"）
            if not core_done and len(core) >= 2 and not WIKI.search(raw):
                m = re.search(re.escape(core), stripped)
                if m and not any(overlaps(m.span(), s) for s in protected_spans(raw)):
                    a, b = m.span()
                    out[i] = pre + stripped[:a] + "**" + core + "**" + stripped[b:]
                    core_done = True
                    style_stats["term"] += 1
                    n_style += 1
                    continue
            prot = protected_spans(raw)
            off = len(pre)

            def free(sp, _prot=prot, _off=off):
                return not any(overlaps((sp[0] + _off, sp[1] + _off), s) for s in _prot)

            # B) 行首术语定义 → 加粗（术语须无标点、不以「的」结尾）
            m = DEF_MARK.match(stripped)
            if m and free(m.span(1)) and not DEF_BAD.search(m.group(1)):
                out[i] = pre + "**" + m.group(1) + "**" + stripped[m.end(1):]
                style_stats["def"] += 1
                n_style += 1
                continue
            # C) 风险/易错点 → 红底高亮
            m = RISK_MARK.search(stripped)
            if m and free(m.span()):
                s, e = m.span()
                out[i] = pre + stripped[:s] + "[[\\h:red|" + stripped[s:e] + "]]" + stripped[e:]
                style_stats["risk"] += 1
                n_style += 1
                continue
            # C2) 书名 / 标准号 → 下划线标注
            m = BOOK.search(stripped) or STANDARD.search(stripped)
            if m and free(m.span()):
                s, e = m.span()
                out[i] = pre + stripped[:s] + "[[\\u|" + stripped[s:e] + "]]" + stripped[e:]
                style_stats["book"] += 1
                n_style += 1
                continue
            # C3) 结论/总结句 → 黄底高亮（句中亦可，须前接标点或行首）
            m = re.search(r"(?:^|[，。；：、）\)\"'])" + "(?:" + "|".join(CONC_LEAD) + ")",
                          stripped)
            if m:
                s = m.start() + (0 if m.start() == 0 else 1)
                tail = stripped[s:]
                kw = next(k for k in CONC_LEAD if tail.startswith(k))
                rest = tail[len(kw):]
                cut = re.split(r"[。；]", rest, maxsplit=1)[0]
                seg = kw + (cut if 0 < len(cut) <= 36 else "")
                if len(seg) >= 5 and free((s, s + len(seg))):
                    out[i] = pre + stripped[:s] + "[[\\h|" + seg + "]]" + rest[len(seg) - len(kw):]
                    style_stats["conc"] += 1
                    n_style += 1
                    continue
            # D) 警示 / 要点：警示类允许句中，要点类要求行首
            hit = None
            for kw in WARN_LEAD:
                if stripped.startswith(kw):
                    hit = (0, kw, "warn", "\\h:red")
                    break
            if hit is None:
                m = re.search(r"(?:^|[，。；：、）\)\"'])" + "(" + "|".join(WARN_LEAD) + ")",
                              stripped)
                if m:
                    s = m.start() + (0 if m.start() == 0 else 1)
                    hit = (s, m.group(1), "warn", "\\h:red")
            if hit is None:
                kw = next((k for k in KEY_LEAD if stripped.startswith(k)), None)
                if kw:
                    hit = (0, kw, "key", "\\h")
            if hit is None:
                m = re.search(r"(?:^|[，。；：、）\)\"'])" + "(" + "|".join(("必须", "应当", "应该", "不能"))
                              + ")", stripped)
                if m:
                    s = m.start() + (0 if m.start() == 0 else 1)
                    hit = (s, m.group(1), "key", "\\h")
            if hit:
                s, kw, tag, color = hit
                rest = stripped[s + len(kw):]
                if rest[:1] in ("：", "，", ":", " "):
                    body_rest = rest[1:]
                    cut = re.split(r"[。；]", body_rest, maxsplit=1)[0]
                    seg = kw + rest[:1] + (cut if 0 < len(cut) <= 30 else "")
                    tail = body_rest[len(cut):] if 0 < len(cut) <= 30 else body_rest
                else:
                    cut = re.split(r"[。；]", rest, maxsplit=1)[0]
                    seg = kw + (cut if 0 < len(cut) <= 30 else "")
                    tail = rest[len(seg) - len(kw):]
                if len(seg) < 5 or not free((s, s + len(seg))):   # 太短或与链接重叠 → 跳过
                    continue
                out[i] = pre + stripped[:s] + f"[[{color}|{seg}]]" + tail
                style_stats[tag] += 1
                n_style += 1
                continue

    # ---------- 5) 生成 sidecar ----------
    first_occ = {}
    for i, l in enumerate(out):
        first_occ.setdefault(l, i)
    kps, empty_kp = [], []
    for n, (hi, nxt) in enumerate(bounds):
        row = kp_rows[hi + 1]
        name = row["name"].strip()          # kb-spec §2：name 必须与正文标题一致（含编号）
        body = [i for i in range(hi + 1, nxt) if out[i].strip()]
        if not body:
            # 正文全在子节里：range 退化为标题行本身，但仍建 KP，
            # 这样节 → 子节之间才会被系统生成 contain 边（kb-spec §4）。
            empty_kp.append(name)
            kps.append({
                "id": row["id"],
                "name": name,
                "range": {
                    "start": {"snippet": out[hi], "line_hint": hi + 1},
                    "end": {"snippet": out[hi], "line_hint": hi + 1},
                },
            })
            continue
        end = None
        for i in reversed(body):
            if not out[i].lstrip().startswith("!") and first_occ[out[i]] >= hi:
                end = i
                break
        if end is None:
            for i in reversed(body):
                if first_occ[out[i]] >= hi:
                    end = i
                    break
        if end is None:
            end = body[-1]
        kps.append({
            "id": row["id"],
            "name": name,
            "range": {
                "start": {"snippet": out[hi], "line_hint": hi + 1},
                "end": {"snippet": out[end], "line_hint": end + 1},
            },
        })

    sc = {"schema_version": 1, "file": f"教材/{fname}", "knowledge_points": kps}
    print(f"  [{fname}] 标题重排={len(heads)} KP={len(kps)} 其中空正文节级={len(empty_kp)} "
          f"链接 同章={link_stats['same']} 跨章={link_stats['cross']} "
          f"样式 术语={style_stats['term']} 定义={style_stats['def']} 结论={style_stats['conc']} "
          f"警示={style_stats['warn']} 要点={style_stats['key']} 风险={style_stats['risk']} "
          f"书名={style_stats['book']}")

    if apply:
        open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
        os.makedirs(SC, exist_ok=True)
        with open(os.path.join(SC, fname.replace(".md", ".memoria.yaml")),
                  "w", encoding="utf-8") as f:
            yaml.safe_dump(sc, f, allow_unicode=True, sort_keys=False, width=4096)
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    by_file, terms = load_roster()
    files = [args.file] if args.file else (sorted(f for f in os.listdir(MD) if f.endswith(".md"))
                                           if args.all else [])
    if not files:
        print("请指定 --file <名> 或 --all")
        return
    print(f"术语表 {len(terms)} 条；模式={'写入' if args.apply else '预演'}")
    tot = 0
    for f in files:
        sc = build_file(f, by_file, terms, apply=args.apply)
        tot += len(sc["knowledge_points"])
    print(f"合计 KP = {tot}")


if __name__ == "__main__":
    main()
