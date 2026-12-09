# -*- coding: utf-8 -*-
"""将 md 中的 HTML <table> 转换为 Markdown 管道表格。"""
import glob
import html as html_mod
import os
import re
import sys

CELL_RE = re.compile(r"<t[dh][^>]*>(.*?)</t[dh]>", re.S)
TR_RE = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)


def clean_cell(text):
    """清理单元格：去标签、解实体、压缩空白、转义管道符。"""
    text = re.sub(r"<br\s*/?>", " ", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html_mod.unescape(text)
    text = re.sub(r"[ \t]+", " ", text).strip()
    text = text.replace("|", "\\|")
    # 折叠单元格内部换行
    text = re.sub(r"\s*\n\s*", " ", text)
    return text


def table_to_md(match):
    html_body = match.group(0)
    trs = TR_RE.findall(html_body)
    if not trs:
        return html_body
    rows = []
    for tr in trs:
        cells = [clean_cell(c) for c in CELL_RE.findall(tr)]
        if cells:
            rows.append(cells)
    if not rows:
        return html_body
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    lines = []
    header = rows[0]
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + "---|" * ncol)
    for r in rows[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def process_book(book):
    md_dir = rf"D:\AAA_Courses\{book}\教材"
    n_tables = 0
    n_files = 0
    for md_path in sorted(glob.glob(os.path.join(md_dir, "*.md"))):
        with open(md_path, encoding="utf-8") as f:
            text = f.read()
        new, count = re.subn(r"<table>.*?</table>", table_to_md, text, flags=re.S)
        if count:
            with open(md_path, "w", encoding="utf-8") as f:
                f.write(new)
            n_tables += count
            n_files += 1
            print(f"  {os.path.basename(md_path)}: 转换 {count} 处")
    print(f"[{book}] 共转换 {n_tables} 处 / {n_files} 个文件")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for b in sys.argv[1:]:
            process_book(b)
    else:
        for b in ["数字通信原理", "计算机网路", "软件工程概论", "现代操作系统"]:
            process_book(b)
