# -*- coding: utf-8 -*-
"""从 merged 全本 md 构建教材结构（通用多书）。
用法: python build_book.py <book_key>   可用: 数字通信原理, 计算机图形学
流程: 清理段注释 -> HTML <table> 转管道表 -> 识别正文章标题/附录 -> 拆分 ->
      images 落位 .memoria/images/ -> 图片引用改写 -> 校验引用完整性
"""
import html as html_mod
import os
import re
import shutil
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, r"D:\AAA_Courses")
from convert_tables import table_to_md  # 复用表格转换

CH_RE = re.compile(r"^##\s*第\s*(\d+)\s*章\s*(.*)$")


def clean_name(name):
    return re.sub(r'[\\/:*?"<>|\s]+', "_", name).strip("_")


def is_toc_entry(line):
    """目录条目标题行特征：含 '…'/'....' 或以数字页码结尾。"""
    return ("…" in line or "...." in line) or bool(re.search(r"\d$", line.strip()))


BOOKS = {
    "数字通信原理": {
        "src_md": r"D:\AAA_Courses\实验对比\数通_hybrid_full\merged\数字通信原理_hybrid_全本.md",
        "src_img": r"D:\AAA_Courses\实验对比\数通_hybrid_full\merged\images",
        "out": r"D:\AAA_Courses\实验对比\数通_hybrid_full\教材_new",
        "front_name": "00_前言与目录.md",
        "expect": list(range(1, 13)),
        "appendix_re": re.compile(r"^#{0,3}\s*附录\s*缩写索引表"),
        "appendix_name": "13_附录_缩写索引表.md",
    },
    "计算机图形学": {
        "src_md": r"D:\AAA_Courses\实验对比\图形学_hybrid_full\merged\计算机图形学_hybrid_全本.md",
        "src_img": r"D:\AAA_Courses\实验对比\图形学_hybrid_full\merged\images",
        "out": r"D:\AAA_Courses\实验对比\图形学_hybrid_full\教材_new",
        "front_name": "00_封面与前言.md",
        "expect": list(range(1, 14)),
        "appendix_re": re.compile(r"^#{0,3}\s*附录\s*[A-Za-z]?\s*[^0-9…]"),  # 附录 A / 附录B ...
        "appendix_name": "14_附录与参考文献.md",
    },
    "计算机网络": {
        "mode": "net",
        "src_md": r"D:\AAA_Courses\实验对比\计算机网络_hybrid_full\merged\计算机网络_hybrid_全本.md",
        "src_img": r"D:\AAA_Courses\实验对比\计算机网络_hybrid_full\merged\images",
        "out": r"D:\AAA_Courses\实验对比\计算机网络_hybrid_full\教材_new",
        "front_name": "00_前言与目录.md",
        "expect": list(range(1, 10)),
        "appendix_re": None,
    },
    "现代操作系统": {
        "mode": "net",
        "src_md": r"D:\AAA_Courses\实验对比\操作系统_hybrid_full\merged\现代操作系统_hybrid_全本.md",
        "src_img": r"D:\AAA_Courses\实验对比\操作系统_hybrid_full\merged\images",
        "out": r"D:\AAA_Courses\实验对比\操作系统_hybrid_full\教材_new",
        "front_name": "00_前言与目录.md",
        "expect": list(range(1, 14)),
        "appendix_re": None,
    },
    "软件工程概论": {
        "chapter_names": [
            "软件与软件工程的概念", "软件生存期模型", "软件需求获取与结构化分析方法",
            "结构化设计方法", "面向对象方法与UML", "面向对象分析",
            "软件体系结构与设计模式", "面向对象设计", "软件实现",
            "软件测试方法", "软件维护", "软件过程与软件过程改进",
            "软件项目管理", "软件工程标准及软件文档", "软件人员的职业道德和社会责任",
        ],
        "src_md": r"D:\AAA_Courses\实验对比\软工_hybrid_full\merged\软件工程概论_hybrid_全本.md",
        "src_img": r"D:\AAA_Courses\实验对比\软工_hybrid_full\merged\images",
        "out": r"D:\AAA_Courses\实验对比\软工_hybrid_full\教材_new",
        "front_name": "00_前言与目录.md",
        "expect": list(range(1, 16)),
        "appendix_re": None,
    },
}


def build(cfg):
    src = cfg["src_md"]
    out = cfg["out"]
    img_out = os.path.join(out, ".memoria", "images")
    os.makedirs(img_out, exist_ok=True)
    with open(src, encoding="utf-8") as f:
        text = f.read()

    # 1) 清理段注释 + 表格转换
    text = re.sub(r"<!-- ===== 分段 seg_[0-9a-z]+ 结束（后续接续下一页） ===== -->\s*", "", text)
    text, ntab = re.subn(r"<table>.*?</table>", table_to_md, text, flags=re.S)
    print(f"[1] 表格转换 {ntab} 处")
    lines = text.splitlines(keepends=True)

    # 2) 章边界
    chaps = []
    if cfg.get("chapter_names"):
        # 章名表模式（软工）：正文标题层级不统一，用目录中的章名在正文标题行中按序定位
        names = cfg["chapter_names"]
        heads = [(i, ln.strip()) for i, ln in enumerate(lines) if re.match(r"^#{1,3}\s+\S", ln.strip())]
        prev = 0
        for n, name in enumerate(names, 1):
            key = name.replace(" ", "")
            found = None
            for i, h in heads:  # 精确
                if i <= prev:
                    continue
                if re.sub(r"^#{1,3}\s+", "", h).replace(" ", "") == key:
                    found = i
                    break
            if found is None:  # 包含
                for i, h in heads:
                    if i <= prev:
                        continue
                    if key in h.replace(" ", ""):
                        found = i
                        break
            if found is None:  # 兜底：第N章 标题行
                for i, ln in enumerate(lines):
                    if i <= prev:
                        continue
                    if re.match(rf"^#{{1,3}}\s*第\s*{n}\s*章", ln.strip()):
                        found = i
                        break
            if found is not None:
                chaps.append((found, n, name))
                prev = found
    elif cfg.get("mode") == "net":
        # 计算机网络：正文以 ## X.1 <标题> 起始（无'第X章'标题行）；排除子节 X.1 .N 与目录条目
        net_pat = re.compile(r"^##\s+(\d+)\.1\s+([^.\d].*)$")
        for i, ln in enumerate(lines):
            s = ln.strip()
            if not s.startswith("## ") or re.search(r"\d$", s):
                continue  # 目录条目以页码数字结尾
            m = net_pat.match(s)
            if not m:
                continue
            ch = int(m.group(1))
            if chaps and ch <= chaps[-1][1]:
                continue  # 保持章号递增
            chaps.append((i, ch, m.group(2).strip()))
    else:
        for i, ln in enumerate(lines):
            m = CH_RE.match(ln.strip())
            if not m or is_toc_entry(ln):
                continue
            chaps.append((i, int(m.group(1)), m.group(2).strip()))
    nums = [c for _, c, _ in chaps]
    if nums != cfg["expect"]:
        print(f"[!] 章号序列与预期不符: {nums} != {cfg['expect']}")
    print(f"[2] 正文章节 {len(chaps)} 个: {nums}")

    # 3) 附录起点（正文区最后一个匹配 appendix_re 且非目录条目）
    app_pos = None
    if cfg.get("appendix_re") is not None:
        for i, ln in enumerate(lines):
            s = ln.strip()
            if cfg["appendix_re"].match(s) and not is_toc_entry(ln):
                if chaps and i > chaps[0][0]:  # 正文区之内/之后
                    app_pos = i
    print(f"[2] 附录起点: 行 {app_pos}")

    # 4) 拆分输出
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(img_out, exist_ok=True)
    n_img = 0
    for fn in os.listdir(cfg["src_img"]):
        if fn.lower().endswith(".jpg"):
            shutil.copy2(os.path.join(cfg["src_img"], fn), os.path.join(img_out, fn))
            n_img += 1
    print(f"[3] 图片 {n_img} 张")

    def write_md(fname, content):
        content = content.replace("](images/", "](.memoria/images/")
        p = os.path.join(out, fname)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content.rstrip() + "\n")
        return p

    written = []
    if chaps:
        first = chaps[0][0]
        write_md(cfg["front_name"], "".join(lines[:first]))
        written.append((cfg["front_name"], first))
        ends = [c[0] for c in chaps[1:]] + ([app_pos] if app_pos is not None else [len(lines)])
        for idx, ((start, ch, title), end) in enumerate(zip(chaps, ends)):
            if cfg.get("mode") == "net":
                fname = f"{idx + 1:02d}_第{ch}章.md"
            else:
                fname = f"{idx + 1:02d}_第{ch}章_{clean_name(title)}.md"
            write_md(fname, "".join(lines[start:end]))
            written.append((fname, end - start))
    if app_pos is not None:
        write_md(cfg["appendix_name"], "".join(lines[app_pos:]))
        written.append((cfg["appendix_name"], len(lines) - app_pos))

    # 5) 校验
    img_files = set(os.listdir(img_out))
    total = miss = 0
    for fname, _ in written:
        with open(os.path.join(out, fname), encoding="utf-8") as f:
            content = f.read()
        refs = re.findall(r"!\[[^\]]*\]\(\.memoria/images/([^)]+)\)", content)
        total += len(refs)
        for r in refs:
            if r not in img_files:
                miss += 1
    print(f"[4] 引用总数 {total}，缺失 {miss}")
    for fname, n in written:
        print(f"    {fname} ({n} 行)")
    print(f"输出: {out}")


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "数字通信原理"
    build(BOOKS[key])
