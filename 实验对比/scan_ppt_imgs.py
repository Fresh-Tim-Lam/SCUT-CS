# -*- coding: utf-8 -*-
"""按 docs/format.md 规范检查 ppt md 的图片格式：
1) 图片是否独立成行（![](...) 前后无其它文本）
2) alt 是否为空（会渲染成图下 caption）
3) title 属性是否存在/合法（key=value 逗号列表）
4) url 是否本地相对路径且文件存在
5) 图片块是否被空行包裹（与相邻块间距）
"""
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

IMG = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
TITLE_OK = re.compile(r'^"([a-zA-Z][a-zA-Z-]*=[^,"]*,?\s*)+"$')

for name in sys.argv[1:]:
    p = os.path.join(r"D:\AAA_Courses\数字通信原理\img", name)
    lines = open(p, encoding="utf-8").read().splitlines()
    total = inline = empty_alt = no_blank = no_title = bad_title = 0
    examples = []
    img_dir = os.path.join(r"D:\AAA_Courses\数字通信原理\img", name.replace(".md", "_images"))
    for i, ln in enumerate(lines):
        for m in IMG.finditer(ln):
            total += 1
            alt, url = m.group(1), m.group(2)
            # 独立行？行内其它内容只有空白才叫独立
            stripped = (ln[:m.start()] + ln[m.end():]).strip()
            if stripped:
                inline += 1
                if len(examples) < 6:
                    examples.append(("inline", i + 1, ln[:80]))
            if not alt:
                empty_alt += 1
            # title 参数（规范 §4.3）
            t = m.group(0)
            has_title = re.search(r'"([^"]*)"\s*\)$', t)
            if not has_title:
                no_title += 1
            else:
                inner = has_title.group(1)
                # 形如 width=300,align=center 或 name=hide
                if not all(re.match(r"^[a-zA-Z][a-zA-Z-]*=", seg.strip()) for seg in inner.split(",") if seg.strip()):
                    bad_title += 1
            # 与上一非空行/下一非空行是否空行分隔
            prev = lines[i - 1] if i > 0 else ""
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if prev.strip() or nxt.strip():
                no_blank += 1
                if len(examples) < 12 and not any(e[0] == "no_blank" for e in examples):
                    examples.append(("no_blank", i + 1, ln[:60]))
            # url 本地存在性
            if not url.startswith(("http", "data:")):
                fname = os.path.basename(url)
                if not os.path.exists(os.path.join(img_dir, fname)):
                    examples.append(("missing", i + 1, url[:50]))
    print(f"== {name}: 图片 {total} | 行内嵌入 {inline} | 空alt {empty_alt} | 无title {no_title} | 坏title {bad_title} | 未空行分隔 {no_blank}")
    for kind, ln, s in examples:
        print(f"    [{kind}] L{ln}: {s}")
