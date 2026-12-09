# -*- coding: utf-8 -*-
"""统一 PPT 图片到 数字通信原理/.memoria/images/：
- 拷贝 {name}_images/*.jpg -> 书根 .memoria/images
- 重写 {name}.md 图片引用 {name}_images/ -> ../.memoria/images/
- 校验后删除原 {name}_images 目录
"""
import os
import re
import shutil
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"D:\AAA_Courses\数字通信原理"
IMG_LIB = os.path.join(ROOT, ".memoria", "images")
IMG = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
names = sys.argv[1:] or ["ppt1", "ppt2"]
for name in names:
    md = os.path.join(ROOT, "img", f"{name}.md")
    src_img = os.path.join(ROOT, "img", f"{name}_images")
    if not os.path.isdir(src_img):
        print(name, "无 _images 目录，跳过"); continue
    # 拷贝
    n = 0
    for f in os.listdir(src_img):
        if f.lower().endswith(".jpg"):
            dst = os.path.join(IMG_LIB, f)
            if not os.path.exists(dst):
                shutil.copy2(os.path.join(src_img, f), dst)
            n += 1
    # 重写引用
    text = open(md, encoding="utf-8").read()
    def repl(m):
        alt, url = m.group(1), m.group(2)
        if url.startswith(f"{name}_images/"):
            return f"![{alt}](../.memoria/images/{url.split('/',1)[1]})"
        return m.group(0)
    new = IMG.sub(repl, text)
    open(md, "w", encoding="utf-8").write(new)
    # 校验
    refs = re.findall(r"!\[[^\]]*\]\(\.\./\.memoria/images/([^)]+)\)", new)
    miss = [r for r in refs if not os.path.exists(os.path.join(IMG_LIB, r))]
    print(f"{name}: 拷贝 {n} 张, 引用 {len(refs)}, 缺失 {len(miss)}")
    if not miss:
        shutil.rmtree(src_img, ignore_errors=True)
        print(f"{name}: 已删除原 {name}_images")
    else:
        print(f"{name}: 保留 {name}_images（有缺失引用）")
