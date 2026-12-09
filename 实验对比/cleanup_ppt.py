# -*- coding: utf-8 -*-
"""清理 vlm md 中的标记泄漏 token：<|xxx|> 序列 与 孤立 marker。"""
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

p = r"D:\AAA_Courses\数字通信原理\img\数字通信原理_课件ppt1.md"
text = open(p, encoding="utf-8").read()
before = text.count("<|")
# 移除形如 <|token|...|> 的泄漏标记（可嵌套/跨内容），保留合法 <details>/<summary>
text2 = re.sub(r"<\|.*?\|>", "", text, flags=re.S)
after = text2.count("<|")
# 清理可能残留的空 summary 与多余空白
text2 = re.sub(r"\n{3,}", "\n\n", text2)
open(p, "w", encoding="utf-8").write(text2)
print(f"<| 出现次数: {before} -> {after}")
