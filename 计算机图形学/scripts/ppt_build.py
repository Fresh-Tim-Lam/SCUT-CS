# -*- coding: utf-8 -*-
"""
课件 PDF → 结构化 Markdown（文字层抽取 + 插图裁切）
输出到 _ppt_stage/：images/（裁切图）  md/（正文）
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ocr_deps"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import fitz

PPT_DIR = r"D:\AAA_Courses\计算机图形学\ppt"
STAGE = r"D:\AAA_Courses\实验对比\图形学_ppt_stage"
IMG_DIR = os.path.join(STAGE, "images")
MD_DIR = os.path.join(STAGE, "md")

ZOOM = 3.0                 # 渲染倍率 ≈ 216 DPI
MAX_W = 2400               # 单图最大像素宽
MIN_FIG_AREA = 0.012       # 插图最小面积占比
SLIDE_IMG_AREA = 0.90      # 整页位图判定
DROP_TEXT_AREA = 0.60      # 超过此占比的插图不吞并正文文字
JOIN_GAP_RATIO = 0.55      # 矢量合并间距（相对短边）
TXT_OVERLAP_VEC = 0.35     # 矢量簇文字占比上限
TXT_OVERLAP_RASTER = 0.75  # 位图簇文字占比上限
MIN_VEC_ITEMS = 10         # 矢量簇成为插图的图元数下限

LECTURES = [
    {"key": "l1", "file": "Lecture1.pdf", "out": "01_第一讲_从像素到虚拟世界.md",
     "title": "第一讲：从像素到虚拟世界"},
    {"key": "l2", "file": "Lecture2.pdf", "out": "02_第二讲_图形学的数学基础.md",
     "title": "第二讲：图形学的数学基础"},
    {"key": "l4", "file": "Lecture4.pdf", "out": "04_第四讲_变换、相机与投影.md",
     "title": "第四讲：变换、相机与投影"},
    {"key": "l5", "file": "Lecture5.pdf", "out": "05_第五讲_光栅化、采样与抗锯齿.md",
     "title": "第五讲：光栅化、采样与抗锯齿"},
    {"key": "sc", "file": "4- Line Segment and Polygon Scan Conversion.pdf",
     "out": "线段与多边形扫描转换.md", "title": "线段与多边形扫描转换"},
]


# ---------------- 几何工具 ----------------
def inter_area(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def overlap(a, b, gap):
    return not (a[2] + gap < b[0] or b[2] + gap < a[0] or
                a[3] + gap < b[1] or b[3] + gap < a[1])


def union(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def area(r):
    return max(0.0, r[2] - r[0]) * max(0.0, r[3] - r[1])


class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def join(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


# ---------------- 页面元素采集 ----------------
def collect(page):
    """返回 (text_lines, raster_elems, vector_elems)"""
    W, H = page.rect.width, page.rect.height
    lines = []
    for blk in page.get_text("dict")["blocks"]:
        if blk.get("type") != 0:
            continue
        for ln in blk["lines"]:
            txt = "".join(sp["text"] for sp in ln["spans"]).strip()
            if not txt:
                continue
            bb = tuple(ln["bbox"])
            lines.append({"t": txt, "s": max(sp["size"] for sp in ln["spans"]), "bb": bb})

    rasters = []
    for info in page.get_image_info(xrefs=True):
        rasters.append({"bb": tuple(info["bbox"]), "xref": info.get("xref"),
                        "px": (info["width"], info["height"])})

    vectors = []
    try:
        draws = page.get_drawings()
    except Exception:
        draws = []
    for dr in draws:
        r = dr["rect"]
        bb = (r.x0, r.y0, r.x1, r.y1)
        vectors.append({"bb": bb, "items": len(dr.get("items", [])),
                        "fill": dr.get("fill"), "stroke": dr.get("color")})
    return lines, rasters, vectors


def is_backdrop(bb, W, H):
    """整页背景 / 页眉页脚横条"""
    a = area(bb) / (W * H)
    if a >= 0.985:
        return True
    if (bb[3] - bb[1]) <= 0.13 * H and (bb[2] - bb[0]) >= 0.90 * W:
        return True
    return False


def is_container(v, W, H):
    """卡片 / 文字高亮底 / 分隔线：大面积且图元极少的规则矩形。

    注意：不能按「图元少」一律判容器，否则箭头、小圆、括号等绘制基元会被全部滤掉
    （Lecture2 的示意图即由大量 <=4 图元的小形状构成）。
    """
    bb = v["bb"]
    a = area(bb) / (W * H)
    if v["items"] <= 2 and a >= 0.001:
        return True
    if v["items"] <= 5 and a >= 0.004:
        return True
    # 水平/垂直细线（强调条、下划线、坐标轴、网格线）
    if (bb[3] - bb[1]) < 2.5 or (bb[2] - bb[0]) < 2.5:
        return True
    return False


def strip_ui_lines(lines, W, H):
    """剔除页眉页脚与右上角导航标签"""
    out = []
    dropped = 0
    for l in lines:
        y0, y1 = l["bb"][1], l["bb"][3]
        if y1 < 0.115 * H or y0 > 0.945 * H:
            dropped += 1
            continue
        if y0 < 0.15 * H and l["bb"][0] > 0.78 * W and l["s"] < 12:
            dropped += 1
            continue
        out.append(l)
    return out, dropped


# ---------------- 插图裁切 ----------------
def build_clusters(vectors, rasters, W, H):
    """合并图形基元为候选簇。

    采用双层间隙：散点/微小标记之间允许较大间距（否则散点图永远聚不成一张插图），
    而普通基元之间只用小间距（否则相邻的两张独立插图会被误并成一张）。
    """
    page_a = W * H
    small_gap = 4.0
    large_gap = max(11.0, 0.045 * min(W, H))
    tiny_area = 0.006 * page_a
    tiny_items = 8

    def is_tiny(c):
        if c[1] == "vec":
            return c[2] <= tiny_items and area(c[0]) < tiny_area
        return c[3] < tiny_area

    cands = []          # [bb, kind, items, ras_area]
    for v in vectors:
        if is_backdrop(v["bb"], W, H):
            continue
        if is_container(v, W, H):
            continue
        cands.append([v["bb"], "vec", v["items"], 0.0])
    for r in rasters:
        if area(r["bb"]) / page_a < 0.003:
            continue
        cands.append([r["bb"], "ras", 1, area(r["bb"])])
    if not cands:
        return []

    tiny = [is_tiny(c) for c in cands]
    dsu = DSU(len(cands))
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            gap = large_gap if (tiny[i] and tiny[j]) else small_gap
            if overlap(cands[i][0], cands[j][0], gap):
                dsu.join(i, j)

    groups = {}
    for i, c in enumerate(cands):
        groups.setdefault(dsu.find(i), []).append(c)

    clusters = []
    for items in groups.values():
        bb = items[0][0]
        for c in items[1:]:
            bb = union(bb, c[0])
        vec_items = sum(c[2] for c in items if c[1] == "vec")
        ras_area = sum(c[3] for c in items if c[1] == "ras")
        clusters.append({"bb": bb, "vec_items": vec_items, "ras_area": ras_area,
                         "members": items})
    return clusters


def classify_clusters(clusters, lines, W, H):
    """判定插图 / 整页幻灯图 / 丢弃"""
    page_a = W * H
    text_boxes = [l["bb"] for l in lines]
    kept = []
    for c in clusters:
        bb = c["bb"]
        a = area(bb)
        if a <= 0:
            continue
        txt = sum(min(inter_area(bb, tb), area(tb)) for tb in text_boxes)
        txt_ratio = min(1.0, txt / a)
        ratio = a / page_a

        if c["ras_area"] / page_a >= SLIDE_IMG_AREA:
            c["kind"] = "slide"
            kept.append(c)
            continue
        if c["ras_area"] / page_a >= 0.005 and txt_ratio < TXT_OVERLAP_RASTER:
            c["kind"] = "fig"
            kept.append(c)
            continue
        if (c["vec_items"] >= MIN_VEC_ITEMS and MIN_FIG_AREA <= ratio <= 0.92
                and txt_ratio < TXT_OVERLAP_VEC):
            c["kind"] = "fig"
            kept.append(c)
            continue
    return kept


def crop_figure(page, doc, cluster, key, pno, idx):
    """裁切并落盘，返回文件名"""
    bb = fitz.Rect(*cluster["bb"])
    bb = fitz.Rect(max(0, bb.x0 - 2), max(0, bb.y0 - 2),
                   min(page.rect.x1, bb.x1 + 2), min(page.rect.y1, bb.y1 + 2))
    name = f"cgppt_{key}_p{pno:03d}_f{idx}.png"
    path = os.path.join(IMG_DIR, name)

    if cluster["kind"] == "slide":
        # 优先抽取原始嵌入位图，保真最高
        for m in cluster["members"]:
            for r in (m,):
                pass
        xref = None
        for info in page.get_image_info(xrefs=True):
            if area(tuple(info["bbox"])) >= SLIDE_IMG_AREA * page.rect.width * page.rect.height:
                xref = info.get("xref")
                break
        if xref:
            try:
                data = doc.extract_image(xref)
                if data and data.get("image"):
                    ext = data.get("ext", "png")
                    name = f"cgppt_{key}_p{pno:03d}_slide.{ 'jpg' if ext in ('jpeg','jpg') else ext }"
                    path = os.path.join(IMG_DIR, name)
                    with open(path, "wb") as f:
                        f.write(data["image"])
                    return name
            except Exception:
                pass

    zoom = ZOOM
    if bb.width * zoom > MAX_W:
        zoom = MAX_W / bb.width
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=bb, colorspace=fitz.csRGB)
    pix.save(path)
    return name


# ---------------- 版面还原（XY-cut） ----------------
def _find_cut(boxes, axis, min_gap):
    """在合并后的区间投影里找最大的空隙中点作为切线位置。"""
    lo = 1 if axis == 1 else 0
    hi = 3 if axis == 1 else 2
    ivals = sorted((b["bb"][lo], b["bb"][hi]) for b in boxes)
    merged = []
    for s, e in ivals:
        if merged and s <= merged[-1][1] + 1e-6:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    best = None
    for a, b in zip(merged, merged[1:]):
        w = b[0] - a[1]
        if w >= min_gap and (best is None or w > best[1]):
            best = ((a[1] + b[0]) / 2, w)
    return best[0] if best else None


def xy_cut(boxes, y_gap, x_gap, depth=0):
    """递归 XY 切分，返回阅读顺序（自上而下、自左而右）。"""
    if not boxes:
        return []
    if len(boxes) == 1 or depth > 14:
        return sorted(boxes, key=lambda b: (round(b["bb"][1] / 8.0), b["bb"][0]))

    for axis, gap in ((1, y_gap), (2, x_gap)):
        cut = _find_cut(boxes, axis, gap)
        if cut is None:
            continue
        hi = 3 if axis == 1 else 2
        first = [b for b in boxes if b["bb"][hi] <= cut]
        second = [b for b in boxes if b["bb"][hi] > cut]
        if first and second:
            return (xy_cut(first, y_gap, x_gap, depth + 1)
                    + xy_cut(second, y_gap, x_gap, depth + 1))

    return sorted(boxes, key=lambda b: (round(b["bb"][1] / 8.0), b["bb"][0]))


def group_lines(lines):
    """把行按「纵向相邻 + 横向重叠 + 字号一致」聚成段落盒。

    必须用并查集而非顺序扫描：多列版面里按 y 排序后相邻的两行往往不在同一列，
    顺序扫描会导致同一列的折行永远无法合并。
    """
    if not lines:
        return []
    n = len(lines)
    dsu = DSU(n)
    for i in range(n):
        ai = lines[i]["bb"]
        hi_i = ai[3] - ai[1]
        for j in range(i + 1, n):
            bj = lines[j]["bb"]
            if abs(lines[i]["s"] - lines[j]["s"]) >= 0.8:
                continue
            # 纵向相邻（允许上下两种顺序）
            gap = max(bj[1] - ai[3], ai[1] - bj[3])
            h = max(hi_i, bj[3] - bj[1])
            if gap > 0.7 * h:
                continue
            if min(ai[2], bj[2]) - max(ai[0], bj[0]) <= 0:
                continue
            dsu.join(i, j)

    groups = {}
    for i, l in enumerate(lines):
        groups.setdefault(dsu.find(i), []).append(l)

    out = []
    for g in groups.values():
        g.sort(key=lambda l: (round(l["bb"][1], 1), l["bb"][0]))
        bb = g[0]["bb"]
        for l in g[1:]:
            bb = union(bb, l["bb"])
        out.append({"bb": bb, "lines": g})
    return out


def render_paragraph(g):
    """段落内：换行间隔大则另起一段"""
    out = []
    prev = None
    for l in g["lines"]:
        if prev is not None:
            gap = l["bb"][1] - prev["bb"][3]
            h = max(prev["bb"][3] - prev["bb"][1], l["bb"][3] - l["bb"][1])
            if gap > 1.5 * h:
                out.append("")
        out.append(l["t"])
        prev = l
    return "\n".join(out)


def _row_structure(lines):
    """把文本格按 y 归行，返回 (行数, 含>=2个互不重叠格的行数)。"""
    rows = []
    for l in sorted(lines, key=lambda x: x["bb"][1]):
        h = l["bb"][3] - l["bb"][1]
        for r in rows:
            if min(r[1], l["bb"][3]) - max(r[0], l["bb"][1]) > 0.45 * h:
                r[0] = min(r[0], l["bb"][1])
                r[1] = max(r[1], l["bb"][3])
                r[2].append(l)
                break
        else:
            rows.append([l["bb"][1], l["bb"][3], [l]])
    multi = 0
    for r in rows:
        its = sorted(r[2], key=lambda x: x["bb"][0])
        cells = 1
        for a, b in zip(its, its[1:]):
            if b["bb"][0] - a["bb"][2] >= 3.0:
                cells += 1
        if cells >= 2:
            multi += 1
    return len(rows), multi


def find_grid_regions(lines, W, H):
    """识别二维网格公式/矩阵区（必须在段落合并之前做）。

    矩阵的文本格会被 group_lines 当成「同一列、纵向相邻」而按列合并，
    之后再判就失效了。因此先用「短文本格 + 邻接」聚簇，再验证其具有
    多行多列的网格结构，成立则整块裁成插图。
    特征：格内文字中位数 <= 8 且 >= 2 行各含 >=2 个互不重叠的格。
    """
    short = [l for l in lines if len(l["t"]) <= 8]
    if len(short) < 4:
        return []
    gap = max(8.0, 0.03 * min(W, H))
    dsu = DSU(len(short))
    for i in range(len(short)):
        for j in range(i + 1, len(short)):
            if overlap(short[i]["bb"], short[j]["bb"], gap):
                dsu.join(i, j)

    comps = {}
    for i, l in enumerate(short):
        comps.setdefault(dsu.find(i), []).append(l)

    out = []
    for g in comps.values():
        if len(g) < 4:
            continue
        _, multi = _row_structure(g)
        if multi < 2:
            continue
        lens = sorted(len(l["t"]) for l in g)
        if lens[len(lens) // 2] > 8:
            continue
        bb = g[0]["bb"]
        for l in g[1:]:
            bb = union(bb, l["bb"])
        if area(bb) / (W * H) < 0.006:
            continue
        out.append({"bb": bb, "lines": g})
    return out


def is_formula_leaf(lines):
    """兜底判断：区域是否为一个二维网格公式块。"""
    if len(lines) < 4:
        return False
    _, multi = _row_structure(lines)
    lens = sorted(len(l["t"]) for l in lines)
    return multi >= 2 and lens[len(lens) // 2] <= 8


# ---------------- 主流程 ----------------
def process_lecture(spec):
    doc = fitz.open(os.path.join(PPT_DIR, spec["file"]))
    key = spec["key"]
    pages_md = []
    stats = {"figures": 0, "slides": 0, "formulas": 0, "dropped_lines": 0,
             "ui_lines": 0, "titles": 0}
    report_pages = []

    for pno in range(doc.page_count):
        page = doc[pno]
        W, H = page.rect.width, page.rect.height
        lines, rasters, vectors = collect(page)

        body, n_ui = strip_ui_lines(lines, W, H)
        stats["ui_lines"] += n_ui
        if not body:
            pages_md.append((pno + 1, "", []))
            continue

        # 标题 = 页面顶部标题带内字号最大的行（可合并同字号的相邻续行）
        band = [l for l in body if (l["bb"][1] + l["bb"][3]) / 2 < 0.22 * H]
        title = ""
        if band:
            head = max(band, key=lambda l: l["s"])
            if head["s"] >= 13:
                picked = [head]
                for l in band:
                    if l is head or abs(l["s"] - head["s"]) >= 0.8:
                        continue
                    bb = union(picked[0]["bb"], picked[0]["bb"])
                    for p in picked:
                        bb = union(bb, p["bb"])
                    gap = max(l["bb"][1] - bb[3], bb[1] - l["bb"][3])
                    h = max(bb[3] - bb[1], l["bb"][3] - l["bb"][1])
                    if gap > 0.8 * h:
                        continue
                    if min(bb[2], l["bb"][2]) - max(bb[0], l["bb"][0]) <= 0:
                        continue
                    picked.append(l)
                picked.sort(key=lambda l: (round(l["bb"][1], 1), l["bb"][0]))
                title = "".join(l["t"] for l in picked)
                title_line_set = set(id(l) for l in picked)
            else:
                title_line_set = set()
        else:
            title_line_set = set()

        clusters = build_clusters(vectors, rasters, W, H)
        kept = classify_clusters(clusters, body, W, H)

        # 落盘插图
        figs = []
        for i, c in enumerate(sorted(kept, key=lambda c: (c["bb"][1], c["bb"][0])), 1):
            name = crop_figure(page, doc, c, key, pno + 1, i)
            c["name"] = name
            c["idx"] = i
            if c["kind"] == "slide":
                stats["slides"] += 1
            else:
                stats["figures"] += 1
            figs.append(c)

        # 文字：剔除标题行 & 被插图吞并的行
        rest = [l for l in body if id(l) not in title_line_set]
        fig_boxes = [c["bb"] for c in figs
                     if c["kind"] == "fig" and area(c["bb"]) / (W * H) < DROP_TEXT_AREA]
        kept_lines = []
        for l in rest:
            cx = (l["bb"][0] + l["bb"][2]) / 2
            cy = (l["bb"][1] + l["bb"][3]) / 2
            inside = any(b[0] - 1 <= cx <= b[2] + 1 and b[1] - 1 <= cy <= b[3] + 1
                         for b in fig_boxes)
            if inside:
                stats["dropped_lines"] += 1
            else:
                kept_lines.append(l)

        # 网格公式/矩阵区：先于段落合并识别，整块裁为插图
        grids = find_grid_regions(rest, W, H)
        grid_ids = set(id(l) for g in grids for l in g["lines"])
        rest = [l for l in rest if id(l) not in grid_ids]

        grid_figs = []
        fig_counter = [len(figs)]          # 与插图簇共用同一计数器，避免编号撞车

        def next_fig_no():
            fig_counter[0] += 1
            return fig_counter[0]

        for g in grids:
            stats["formulas"] += 1
            pseudo = {"bb": g["bb"], "kind": "fig", "members": [],
                      "ras_area": 0.0, "vec_items": 0}
            name = crop_figure(page, doc, pseudo, key, pno + 1, next_fig_no())
            grid_figs.append({"bb": g["bb"], "c": {"name": name}})

        # XY-cut：文字段落盒 + 插图盒（整页幻灯图不参与切分）
        boxes = [{"bb": g["bb"], "type": "text", "g": g} for g in group_lines(rest)]
        for c in figs:
            if c["kind"] != "slide":
                boxes.append({"bb": c["bb"], "type": "fig", "c": c})
        for gf in grid_figs:
            boxes.append({"bb": gf["bb"], "type": "fig", "c": gf["c"]})

        lh = sorted(l["bb"][3] - l["bb"][1] for l in kept_lines)
        med_h = lh[len(lh) // 2] if lh else 10
        y_gap = max(3.0, 0.4 * med_h)
        x_gap = max(8.0, 0.03 * W)

        ordered = xy_cut(boxes, y_gap, x_gap)

        blocks = []
        for b in ordered:
            if b["type"] == "fig":
                blocks.append(("fig", b["c"]))
                continue
            g = b["g"]
            if is_formula_leaf(g["lines"]):
                # 二维网格公式/矩阵：裁成插图，避免线性化后错乱
                pseudo = {"bb": g["bb"], "kind": "fig", "members": [],
                          "ras_area": 0.0, "vec_items": 0}
                name = crop_figure(page, doc, pseudo, key, pno + 1, next_fig_no())
                stats["formulas"] += 1
                blocks.append(("fig", {"name": name}))
            else:
                txt = render_paragraph(g).strip()
                if txt:
                    blocks.append(("text", txt))
        # 整页幻灯图置于末尾
        for c in figs:
            if c["kind"] == "slide":
                blocks.append(("fig", c))

        if title:
            stats["titles"] += 1
        pages_md.append((pno + 1, title, blocks))
        report_pages.append({
            "page": pno + 1, "W": round(W, 1), "H": round(H, 1), "title": title,
            "figures": [{"name": c["name"], "kind": c["kind"],
                         "rect": [round(v, 1) for v in c["bb"]],
                         "area_pct": round(area(c["bb"]) / (W * H) * 100, 2)} for c in figs],
            "grids": [{"name": gf["c"]["name"],
                       "rect": [round(v, 1) for v in gf["bb"]]} for gf in grid_figs],
            "text_lines": len(kept_lines), "dropped_in_fig": len(rest) - len(kept_lines),
        })

    doc.close()
    return pages_md, stats, report_pages


def build_md(spec, pages_md):
    out = [f"# {spec['title']}", "",
           f"> 来源：{spec['file']}（{len(pages_md)} 页课件）",
           "> 说明：正文由课件 PDF 文字层抽取，插图为按版面自动裁切的原图；页眉页脚等版式元素已剔除。", ""]
    prev_title = None
    for pno, title, blocks in pages_md:
        # 连续同名标题不重复输出：合并为一个知识点，避免 sidecar 锚点非唯一
        if title and title != prev_title:
            out.append(f"## {title}")
            out.append("")
        if title:
            prev_title = title
        for kind, val in blocks:
            if kind == "text":
                out.append(val)
                out.append("")
            else:
                out.append(f"![{title or spec['title']}](.memoria/images/{val['name']})")
                out.append("")
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.rstrip() + "\n"


def main():
    os.makedirs(IMG_DIR, exist_ok=True)
    os.makedirs(MD_DIR, exist_ok=True)
    summary = {}
    for spec in LECTURES:
        pages_md, stats, report_pages = process_lecture(spec)
        md = build_md(spec, pages_md)
        with open(os.path.join(MD_DIR, spec["out"]), "w", encoding="utf-8") as f:
            f.write(md)
        summary[spec["key"]] = {"file": spec["file"], "out": spec["out"],
                                "pages": len(pages_md), "stats": stats,
                                "pages_detail": report_pages}
        print(f"[{spec['key']}] {spec['file']} -> {spec['out']}  "
              f"页={len(pages_md)} 插图={stats['figures']} 公式图={stats['formulas']} "
              f"整页图={stats['slides']} 标题={stats['titles']} 剔除UI行={stats['ui_lines']} "
              f"并入插图行={stats['dropped_lines']} 字符={len(md)}")

    with open(os.path.join(STAGE, "build_report.json"), "w", encoding="utf-8") as f:
        import json
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print("已写出 md 与 build_report.json")


if __name__ == "__main__":
    main()
