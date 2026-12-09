# -*- coding: utf-8 -*-
"""通用：把 {name}_ordered 的 N 页解析结果合并、规范化输出为 img/{name}.md。
用法: python merge_ppt.py <name>
- 每页按 0001..NNNN 顺序，从候选源目录 {name}_all_md / {name}_retry_md / {name}_pipe_md
  中取第一个存在 md（vlm > retry-vlm > pipeline）
- 页内插图统一进 {name}_images/，引用重写
- 规范化：details 剥离、页注释->hr、HTML 清除、空行压缩、首尾 hr 删除
"""
import os
import re
import shutil
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\AAA_Courses")
from convert_tables import table_to_md

name = sys.argv[1] if len(sys.argv) > 1 else "ppt1"
IMG_ROOT = r"D:\AAA_Courses\数字通信原理"
BASE = os.path.join(IMG_ROOT, "img")
ORDERED = os.path.join(BASE, f"{name}_ordered")
OUT_MD = os.path.join(BASE, f"{name}.md")
OUT_IMG = os.path.join(IMG_ROOT, ".memoria", "images")   # 统一入知识库根图片库（无前缀引用）
CAND = [os.path.join(BASE, f"{name}_all_md"),
        os.path.join(BASE, f"{name}_retry_md"),
        os.path.join(BASE, f"{name}_pipe_md")]
os.makedirs(OUT_IMG, exist_ok=True)
IMG_REF = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def find_md(page):
    for d in CAND:
        if not os.path.isdir(d):
            continue
        for eng in ("vlm", "ocr"):
            p = os.path.join(d, page, eng, f"{page}.md")
            if os.path.exists(p):
                return p
    return None


pages = sorted(fn[:-4] for fn in os.listdir(ORDERED) if fn.endswith(".png"))
parts = []
n_img = 0
miss_pages = []
for page in pages:
    p = find_md(page)
    if p is None:
        miss_pages.append(page)
        continue
    content = open(p, encoding="utf-8").read()

    def repl(m):
        global n_img
        alt = m.group(1)
        url = m.group(2)
        if url.startswith(("http", "data:")):
            return m.group(0)
        fname = os.path.basename(url.replace("\\", "/"))
        src = os.path.join(os.path.dirname(p), "images", fname)
        if os.path.exists(src):
            if not os.path.exists(os.path.join(OUT_IMG, fname)):
                shutil.copy2(src, os.path.join(OUT_IMG, fname))
            n_img += 1
            return f"![{alt}](.memoria/images/{fname})"
        return m.group(0)

    content = re.subn(r"<table>.*?</table>", table_to_md, content, flags=re.S)[0]
    content = IMG_REF.sub(repl, content)
    parts.append(content.strip())

# 规范化
text = "\n\n---\n\n".join(parts)
text = re.sub(r"<details>(.*?)</details>",
              lambda m: re.sub(r"<summary>.*?</summary>", "", m.group(1), flags=re.S).strip(),
              text, flags=re.S)
text = re.sub(r"<!-- ===== 幻灯片 [0-9]{4} ===== -->", "", text)
text = re.sub(r"<\|.*?\|>", "", text, flags=re.S)
text = re.sub(r"</?[a-zA-Z][a-zA-Z0-9-]*[^>]*>", "", text)
lines = []
in_code = False
for ln in text.split("\n"):
    if ln.lstrip().startswith("```"):
        in_code = not in_code
        lines.append(ln)
        continue
    lines.append(ln if in_code else ln.rstrip())
res, blank = [], 0
for ln in lines:
    if not ln.strip():
        blank += 1
        if blank <= 2:
            res.append("")
    else:
        blank = 0
        res.append(ln)
text = re.sub(r"^---\s*\n+", "", "\n".join(res).strip())
text = text.strip() + "\n"
open(OUT_MD, "w", encoding="utf-8").write(text)
print(f"{name}: 页 {len(pages)} 已并 {len(pages)-len(miss_pages)}，缺失 {miss_pages[:10]}，插图 {n_img}")
print(f"输出 {OUT_MD} 行 {text.count(chr(10))}，html残留 {len(re.findall(r'<[a-zA-Z/][^>]*>', text))}")
