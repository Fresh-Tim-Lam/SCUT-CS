# -*- coding: utf-8 -*-
"""按章节拆分 4 本 MinerU 导出的 Markdown，图片合并到 images/。"""
import os
import re
import shutil

CN_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
          "六": 6, "七": 7, "八": 8, "九": 9, "十": 10, "百": 100}

def cn_to_arabic(s):
    if s.isdigit():
        return int(s)
    total = 0
    for ch in s:
        if ch in CN_NUM:
            total += CN_NUM[ch]
    return total or 0

def clean_name(name):
    return re.sub(r'[\\/:*?"<>|\s]+', "_", name).strip("_")

# 每本书配置：(输入md, 输出目录, 章边界正则, 章号/章名提取)
BOOKS = [
    {
        "name": "数字通信原理",
        "md": r"D:\AAA_Courses\数字通信原理\MinerU导出\数字通信原理\ocr\数字通信原理.md",
        "out": r"D:\AAA_Courses\数字通信原理\按章节",
        "img": r"D:\AAA_Courses\数字通信原理\MinerU导出\数字通信原理\ocr\images",
        # 第X章，带/不带空格
        "regex": re.compile(r"^##\s*第([0-9一二三四五六七八九十百]+)章\s*(.*)$"),
        "chapters": {},  # {起始行: (章号, 章名)}
    },
    {
        "name": "计算机网络",
        "md": r"D:\AAA_Courses\计算机网路\MinerU导出\计算机网络\ocr\计算机网络.md",
        "out": r"D:\AAA_Courses\计算机网路\按章节",
        "img": r"D:\AAA_Courses\计算机网路\MinerU导出\计算机网络\ocr\images",
        "regex": re.compile(r"^##\s*(\d+)\.\d+\s"),
        "chapters": {},
    },
    {
        "name": "软件工程概论",
        "md": r"D:\AAA_Courses\软件工程概论\MinerU导出\软件工程概论\ocr\软件工程概论.md",
        "out": r"D:\AAA_Courses\软件工程概论\按章节",
        "img": r"D:\AAA_Courses\软件工程概论\MinerU导出\软件工程概论\ocr\images",
        "regex": re.compile(r"^#\s+(?!软件工程概论)(.+)$"),
        "chapters": {},
    },
    {
        "name": "现代操作系统",
        "md": r"D:\AAA_Courses\现代操作系统\MinerU导出\现代操作系统\ocr\现代操作系统.md",
        "out": r"D:\AAA_Courses\现代操作系统\按章节",
        "img": r"D:\AAA_Courses\现代操作系统\MinerU导出\现代操作系统\ocr\images",
        "regex": re.compile(r"^##\s*(\d+)\.\d+\s"),
        "chapters": {},
    },
]

for book in BOOKS:
    name = book["name"]
    regex = book["regex"]
    with open(book["md"], encoding="utf-8") as f:
        lines = f.readlines()

    # 1) 定位所有章边界（行号从 0 计）
    boundaries = []
    for i, line in enumerate(lines):
        m = regex.match(line.strip())
        if m:
            if "chapters" in book and book["regex"].pattern.startswith("^##\\s*第"):
                # 数字通信原理：目录里的"第X章"条目可能也是 ## 标题。
                # 目录段位于"目 录"与正文第一个章标题之间，仅取最后一个"第X章"之后不再回退的序列。
                # 简单策略：全部记录，后处理过滤。
                ch = cn_to_arabic(m.group(1))
                title = m.group(2).strip()
                boundaries.append((i, ch, title))
            else:
                g1 = m.group(1)
                if regex.pattern.startswith("^##\\s*(\\d+)"):
                    ch = int(g1)
                    title = ""
                else:  # 软件工程概论：一级标题=章名，章号递增
                    ch = 0
                    title = g1.strip()
                boundaries.append((i, ch, title))

    # 2) 数字通信原理/软件工程概论：过滤前置目录干扰
    if name == "数字通信原理":
        # 只保留单调递增的章号序列（目录在后，正文按序）；取最后一个出现完整递增序列
        # 简化：正文中章号应严格递增；若出现章号 <= 前一章，视为目录条目，丢弃
        kept = []
        prev = 0
        for i, ch, title in boundaries:
            if ch > prev:
                kept.append((i, ch, title))
                prev = ch
        boundaries = kept
        # 补章号：数字通信原理第10章起 = 十
    elif name in ("计算机网络", "现代操作系统"):
        # 小节号模式：仅当章号变化时才切分，章内小节归入同一章
        kept = []
        prev = None
        for i, ch, title in sorted(boundaries, key=lambda x: x[0]):
            if ch != prev:
                kept.append((i, ch, title))
                prev = ch
        boundaries = kept
    elif name == "软件工程概论":
        # 一级标题按出现顺序编号；跳过"目录"中的一级标题（如有）
        seq = 0
        kept = []
        for i, ch, title in boundaries:
            seq += 1
            kept.append((i, seq, title))
        boundaries = kept

    # 3) 切分（先清空旧输出）
    shutil.rmtree(book["out"], ignore_errors=True)
    os.makedirs(book["out"], exist_ok=True)
    img_dest = os.path.join(book["out"], "images")
    os.makedirs(img_dest, exist_ok=True)
    # 复制图片
    for f in os.listdir(book["img"]):
        if f.lower().endswith(".jpg"):
            shutil.copy2(os.path.join(book["img"], f), os.path.join(img_dest, f))

    # 文件序号
    boundaries = sorted(boundaries, key=lambda x: x[0])
    written = []
    for idx, (start, ch, title) in enumerate(boundaries):
        end = boundaries[idx + 1][0] if idx + 1 < len(boundaries) else len(lines)
        content = "".join(lines[start:end]).strip()
        fname = f"{idx + 1:02d}_第{ch}章_{clean_name(title)}.md" if title else f"{idx + 1:02d}_第{ch}章.md"
        fname = fname.rstrip("_") if fname.endswith("_.md") else fname
        fpath = os.path.join(book["out"], fname)
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(content + "\n")
        written.append((fname, len(content.splitlines())))

    # 前置内容（第一个章边界之前）
    if boundaries and boundaries[0][0] > 0:
        front = "".join(lines[:boundaries[0][0]]).strip()
        fpath = os.path.join(book["out"], "00_前言与目录.md")
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(front + "\n")
        written.insert(0, ("00_前言与目录.md", front.count("\n") + 1))

    total_lines = sum(n for _, n in written)
    print(f"== {name}: {len(written)} 个文件, 图片 {len(os.listdir(img_dest))} 张, 总行数 {total_lines}")
    for fn, ln in written:
        print(f"   {fn} ({ln} 行)")
