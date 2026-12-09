# -*- coding: utf-8 -*-
"""将 58 页课件合并 md 按 Memoria 预览格式规范整理为唯一一份 ppt.md：
- 页注释 -> hr 分隔
- <details>/<summary> 折叠块剥离（内容上浮；mermaid/管道表/文本原样保留，类型标签丢弃）
- 残余 HTML 标签清除（预览器按字面显示，不允许残留）
- 行尾空白、多余连续空行清理
"""
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC = r"D:\AAA_Courses\数字通信原理\img\数字通信原理_课件ppt1.md"
DST = r"D:\AAA_Courses\数字通信原理\img\ppt.md"

text = open(SRC, encoding="utf-8").read()

# 1) details 剥离：整体匹配逐块，body 中去掉 summary 后原样保留
def strip_details(m):
    inner = re.sub(r"<summary>.*?</summary>", "", m.group(1), flags=re.S)
    return "\n" + inner.strip() + "\n"
text = re.sub(r"<details>(.*?)</details>", strip_details, text, flags=re.S)

# 2) 页注释 -> hr 分隔
def page_hr(m):
    return "\n\n---\n\n"
text = re.sub(r"<!-- ===== 幻灯片 [0-9]{4} ===== -->", page_hr, text)

# 3) 残余 HTML 标签清理（含 <|> 杂标若漏网）
text = re.sub(r"<\|.*?\|>", "", text, flags=re.S)
text = re.sub(r"</?[a-zA-Z][a-zA-Z0-9-]*[^>]*>", "", text)

# 4) 行尾空白清理 + 压缩连续空行（保留代码块内换行安全：不处理 fenced 内）
lines = text.split("\n")
out = []
in_code = False
for ln in lines:
    if ln.lstrip().startswith("```"):
        in_code = not in_code
        out.append(ln)
        continue
    if in_code:
        out.append(ln)
    else:
        out.append(ln.rstrip())
# 合并多余空行（最多 2 个连续换行）
res = []
blank = 0
for ln in out:
    if not ln.strip():
        blank += 1
        if blank <= 2:
            res.append("")
    else:
        blank = 0
        res.append(ln)
text = "\n".join(res).strip() + "\n"

# 去掉文件首尾多余的 hr（页注释转来）并压缩空行
text = re.sub(r"^---\s*\n+", "", text)
text = re.sub(r"\n+---\s*$", "\n", text)
text = re.sub(r"\n{3,}", "\n\n", text)
text = text.strip() + "\n"
open(DST, "w", encoding="utf-8").write(text)
print("输出", DST, "行数", text.count("\n"))
print("剩余 html 标签:", len(re.findall(r"<[a-zA-Z/][^>]*>", text)))
print("剩余 details:", text.count("<details>"))
