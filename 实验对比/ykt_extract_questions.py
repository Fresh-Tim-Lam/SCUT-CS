import json, re
from pathlib import Path

OCR = Path(r"D:\AAA_Courses\实验对比\ykt_ocr_all.json")
OUT = Path(r"D:\AAA_Courses\计算机网络\PPT题目汇总.md")

LESSON_ORDER = [
    "第1章_绪论_1&2",
    "第1章_绪论_2",
    "第2章_物理层_2",
    "第2章_物理层_2_续",
    "第3章_数据链路层_1",
    "第3章_数据链路层_2",
    "第四章_介质访问控制子层_1",
    "第四章_介质访问控制子层_1&2",
    "第四章_MAC2剩_第五章Part1",
    "第五章_Part1_IPv4协议_续",
    "第五章_Part1_IPv4续_IPv6",
    "第五章_网络层_Part2_路由选择_1",
    "第五章_网络层_Part2_路由选择_2",
    "第五章_网络层_Part3_其他",
    "第六章_传输层_1",
    "第六章_传输层_2",
    "第六章_传输层_3",
    "第七章_应用层_2",
    "实验2_报文抓取和协议分析",
    "实验相关_路由器的基本操作",
]

LOGO_RE = re.compile(r"(華南|华南|年南|西工|某大).{0,4}(理工|大學|大学|大$)")
DATE_RE = re.compile(r"^20\d{2}[/.-]\d{1,2}[/.-]\d{1,2}$")
NUM_RE = re.compile(r"^\d{1,3}$")
TITLE_LIKE = re.compile(r"^(课前热身.*|热身弹幕|弹幕.*|主要内容|讨论.*|思考.*|练习.*|例题.*|课后.*|小测.*|随堂.*)$")


def nice(t):
    return not (
        LOGO_RE.search(t)
        or DATE_RE.search(t)
        or NUM_RE.search(t)
    )


def segments_of(items):
    """把 OCR 项按行聚类并按横向大间距再拆分栏，返回阅读顺序的片段列表"""
    if not items:
        return []
    maxx = max(it[0] for it in items) or 1
    maxy = max(it[1] for it in items) or 1
    tol = max(10.0, 0.022 * maxy)
    gap = max(80.0, 0.13 * maxx)
    its = sorted(items, key=lambda t: (t[1], t[0]))
    rows = []
    for x, y, text in its:
        text = text.strip()
        if not text:
            continue
        if rows and abs(y - rows[-1]["y"]) <= tol:
            rows[-1]["items"].append((x, text))
        else:
            rows.append({"y": y, "items": [(x, text)]})

    segs = []
    for r in rows:
        r["items"].sort()
        cur = None
        for x, text in r["items"]:
            if cur is None or x - cur["last_x"] > gap:
                cur = {"y": r["y"], "x": x, "parts": [text], "last_x": x}
                segs.append(cur)
            else:
                cur["parts"].append(text)
                cur["last_x"] = x
    out = []
    for s in segs:
        out.append({"y": s["y"], "x": s["x"], "text": "".join(s["parts"]).strip()})
    return out


def merge_continuations(segs):
    merged = []
    for s in segs:
        t = s["text"]
        if merged:
            prev = merged[-1]
            prev_t = prev["text"]
            bad_prev = prev_t.endswith(("？", "?", "。", "！", "!", "：", ":", "；", ";", "）", ")"))
            title_prev = TITLE_LIKE.match(prev_t) and "？" not in prev_t and "?" not in prev_t
            # 标题/独立行和下面正文的间距往往偏大，不并
            far = abs(s["y"] - prev["y"]) > max(60.0, 0.09 * (max(x["y"] for x in segs) or 1))
            if (not bad_prev) and (not title_prev) and (not far) and abs(s["y"] - prev["y"]) < 140 and abs(s["x"] - prev["x"]) < 60:
                prev["text"] = prev_t + t
                prev["y"] = s["y"]
                continue
        merged.append({"y": s["y"], "x": s["x"], "text": t})
    return merged


def is_question(t):
    tt = t.strip()
    if not tt or tt in ("?", "？"):
        return False
    return ("？" in tt) or ("?" in tt)


def main():
    data = json.loads(OCR.read_text(encoding="utf-8"))
    by_lesson = {}
    for p, items in data.items():
        fp = Path(p)
        by_lesson.setdefault(fp.parent.name, []).append((fp.name, items))

    lines = []
    lines.append("# 计算机网络 · 全部 PPT 题目汇总")
    lines.append("")
    lines.append("> 来源：`yuketang_ppt_images/` 下 20 堂课共 819 张幻灯片，OCR 全文扫描后抽取所有含问号「？」的片段。")
    lines.append("> 每节标题为 `Pxxx`（对应幻灯片文件）＋该页首行文字；同一张幻灯片的题目按从上到下、从左到右排列。")
    lines.append("")

    total_slides = 0
    total_q = 0
    for lesson in LESSON_ORDER:
        slides = sorted(by_lesson.get(lesson, []), key=lambda t: t[0])
        if not slides:
            continue
        q_slides = []
        for fn, items in slides:
            items = [it for it in items if nice(it[2])]
            segs = merge_continuations(segments_of(items))
            cands = [s["text"] for s in segs if is_question(s["text"])]
            if not cands:
                continue
            title = ""
            for s in segs:
                if nice(s["text"]) and s["text"]:
                    title = s["text"]
                    break
            q_slides.append((fn, title, cands))
            total_slides += 1
            total_q += len(cands)
        if not q_slides:
            continue
        lines.append(f"## {lesson}")
        lines.append("")
        for fn, title, qs in q_slides:
            short = title if len(title) <= 30 else title[:30] + "…"
            lines.append(f"### {fn.replace('.jpg','')}　{short}")
            lines.append("")
            for q in qs:
                lines.append(f"- {q}")
            lines.append("")
        lines.append("---")
        lines.append("")

    lines.append(f"*共命中 {total_slides} 张含题幻灯片、{total_q} 道题。*")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT, "chars", OUT.stat().st_size, "slides", total_slides, "questions", total_q)


if __name__ == "__main__":
    main()
