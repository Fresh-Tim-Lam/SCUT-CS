# -*- coding: utf-8 -*-
"""将 seg_XX 各段 md + images 合并为整本 md。
- 按段序拼接 md（段间插入分页注释标记），各段图片引用相对路径 images/ 保持不变
- 把所有段 images 合并到 merged/images（同名 hash 文件内容相同，覆盖无冲突）
- 段 md 引用检查：引用是否全能在合并 images 中找到
"""
import os
import re
import shutil
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT_BASE = sys.argv[1] if len(sys.argv) > 1 else r"D:\AAA_Courses\实验对比\数通_hybrid_full"
MERGED_MD_NAME = sys.argv[2] if len(sys.argv) > 2 else "数字通信原理_hybrid_全本.md"
MERGED = os.path.join(OUT_BASE, "merged")
IMG_DIR = os.path.join(MERGED, "images")
LOG = []


def log(msg):
    print(msg, flush=True)
    LOG.append(msg)


def find_md(seg_dir):
    for root, _dirs, files in os.walk(seg_dir):
        for f in files:
            if f.endswith(".md"):
                return os.path.join(root, f)
    return None


def main():
    os.makedirs(IMG_DIR, exist_ok=True)
    # 段序：扫描 OUT_BASE 下 seg_* 目录（字典序即页面顺序，含 seg_10a/10b 形态）
    order = sorted(d for d in os.listdir(OUT_BASE) if re.fullmatch(r"seg_[0-9a-z]+", d))
    # 找出已完成段
    segs = []
    for name in order:
        seg_dir = os.path.join(OUT_BASE, name)
        done = os.path.exists(os.path.join(seg_dir, ".done"))
        md = find_md(seg_dir) if done else None
        if md:
            segs.append((name, seg_dir, md))
        else:
            log(f"{name}: 未完成或缺失，跳过")
    if not segs:
        log("没有任何已完成段，退出")
        return
    log(f"已收集 {len(segs)} 个完成段")

    # 段 md 的 images 路径(相对) = md 所在目录
    pages = []
    missing = set()
    for name, seg_dir, md_path in segs:
        md_rel_dir = os.path.dirname(md_path)
        src_img = os.path.join(md_rel_dir, "images")
        with open(md_path, encoding="utf-8") as f:
            content = f.read()
        # 引用校验 + 拷贝图片
        for m in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", content):
            rel = m.group(1).replace("\\", "/")
            if rel.startswith("images/"):
                img_name = os.path.basename(rel)
                s = os.path.join(src_img, img_name)
                if os.path.exists(s):
                    dst = os.path.join(IMG_DIR, img_name)
                    if not os.path.exists(dst):
                        shutil.copy2(s, dst)
                else:
                    missing.add(rel)
        pages.append((name, content))
        log(f"{name}: {os.path.basename(md_path)} 读取完成")

    # 拼接
    parts = []
    total_refs = 0
    for name, content in pages:
        parts.append(f"\n\n<!-- ===== 分段 {name} 结束（后续接续下一页） ===== -->\n\n")
        parts.append(content.rstrip())
        total_refs += len(re.findall(r"!\[[^\]]*\]\([^)]+\)", content))
    full = "".join(parts).strip() + "\n"
    out_md = os.path.join(MERGED, MERGED_MD_NAME)
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(full)
    n_img = len(os.listdir(IMG_DIR))
    log(f"合并完成: {out_md}  | md 引用图总数 {total_refs}  | images 目录文件 {n_img}")
    log(f"缺失引用 {len(missing)} 个: {list(missing)[:10]}")
    log("下一步: 用 split_books.py 按章拆分")


if __name__ == "__main__":
    main()
