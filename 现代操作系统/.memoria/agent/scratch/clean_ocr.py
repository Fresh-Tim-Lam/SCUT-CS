#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清理《现代操作系统》教材 md 中的 PDF 解析残留（mineru 流水线产物）。

处理规则
--------
1) <details> ... </details> 块
   - 块内**含 ```mermaid```**：只删外壳三行（<details> / <summary>…</summary> / </details>），
     mermaid 代码块原样保留。
   - 其余（text_image 乱码、英文自动描述、图表伪数据表）：**整块删除**。
2) <div class="mineru-..." ...> ... </div>：拆壳，保留里面正文，并把 HTML 实体
   (&gt; &lt; &amp; …) 还原成普通字符。
3) 删除后若出现连续空行，只保留一个。

用法（在 Memoria 面板点「运行」，或命令行）
------------------------------------------
    python clean_ocr.py                  # 干跑：只打印报告，一个字节都不改
    python clean_ocr.py --apply          # 应用：改前先把整篇原文备份
    python clean_ocr.py --undo           # 从最近一次备份整体还原
    python clean_ocr.py --keep keep.txt  # 例外清单：每行 "<库内相对路径>:<行号>"
                                         # （该行所在的块会被跳过，不删也不拆壳）

备份位置
--------
    <知识库根>/.memoria/agent/scratch/ocr-clean-backup/<时间戳>/<原相对路径>
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

# 本脚本位于 <知识库根>/.memoria/agent/scratch/ ，往上 3 层就是知识库根
SCRIPT_DIR = Path(__file__).resolve().parent
KB_ROOT = SCRIPT_DIR.parents[2]
SCAN_DIR = KB_ROOT / "教材"
BACKUP_ROOT = SCRIPT_DIR / "ocr-clean-backup"

RE_DETAILS_OPEN = re.compile(r"^<details>\s*$")
RE_DETAILS_CLOSE = re.compile(r"^</details>\s*$")
RE_SUMMARY = re.compile(r"^<summary>(.*?)</summary>\s*$")
RE_MERMAID = re.compile(r"^```\s*mermaid\b")
RE_DIV_OPEN = re.compile(r'^<div\b[^>]*class="[^"]*mineru[^"]*"[^>]*>\s*$')
RE_DIV_CLOSE = re.compile(r"^</div>\s*$")


def load_keep(path: Path | None) -> tuple[dict[str, set[int]], dict[str, set[int]]]:
    """例外清单 -> {相对路径: {行号}}，返回 (不删的块, 要删的块)。"""
    keep: dict[str, set[int]] = {}
    force: dict[str, set[int]] = {}
    if path is None or not path.exists():
        return keep, force
    for raw in path.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("!"):          # !路径:行号  = 强制删除（覆盖上面的保留）
            p, _, ln = s[1:].partition(":")
            force.setdefault(p.strip().replace("\\", "/"), set()).add(int(ln))
        else:
            p, _, ln = s.partition(":")
            keep.setdefault(p.strip().replace("\\", "/"), set()).add(int(ln))
    return keep, force


def sample_of(block: list[str]) -> str:
    """取块内第一行有内容的文字，作报告里的一行摘要。"""
    for line in block[1:]:
        if line.strip():
            return line.strip()[:70]
    return "(空)"


def analyze(lines: list[str], keep_lines: set[int], force_lines: set[int]):
    """返回 (新正文行, 动作清单)。行号为 1 起，含端点。"""
    out: list[str] = []
    actions: list[dict] = []
    i, n = 0, len(lines)

    def swallow_extra_blanks(idx: int) -> int:
        """若已有输出末行是空行、且接下来还是空行 -> 吞掉多余空行。"""
        while out and out[-1].strip() == "" and idx < n and lines[idx].strip() == "":
            idx += 1
        return idx

    while i < n:
        line = lines[i]

        # ---------- 1) <details> 块 ----------
        if RE_DETAILS_OPEN.match(line):
            j = i + 1
            while j < n and not RE_DETAILS_CLOSE.match(lines[j]):
                j += 1
            if j >= n:                                    # 结构不闭合 -> 不动它
                actions.append({"kind": "unbalanced", "start": i + 1, "end": None,
                                "type": "?", "removed": 0, "sample": "(未闭合，已跳过)"})
                out.append(line)
                i += 1
                continue

            block = lines[i:j + 1]
            m = next((k for k, l in enumerate(block) if RE_SUMMARY.match(l)), None)
            stype = RE_SUMMARY.match(block[m]).group(1) if m is not None else "?"
            has_mermaid = any(RE_MERMAID.match(l) for l in block)
            span = range(i + 1, j + 2)
            if (keep_lines & set(span)) and not (force_lines & set(span)):
                out.extend(block)
                actions.append({"kind": "keep", "start": i + 1, "end": j + 1,
                                "type": stype, "removed": 0, "sample": sample_of(block)})
                i = j + 1
                continue

            if has_mermaid:
                inner = list(block[(m + 1 if m is not None else 1):-1])
                while inner and inner[0].strip() == "":
                    inner.pop(0)
                while inner and inner[-1].strip() == "":
                    inner.pop()
                out.extend(inner)
                actions.append({"kind": "unwrap", "start": i + 1, "end": j + 1,
                                "type": stype, "removed": (j + 1 - i) - len(inner),
                                "sample": "保留 ```mermaid``` 代码块"})
            else:
                actions.append({"kind": "drop", "start": i + 1, "end": j + 1,
                                "type": stype, "removed": j + 1 - i,
                                "sample": sample_of(block)})

            i = swallow_extra_blanks(j + 1)
            continue

        # ---------- 2) mineru 的 <div> 壳 ----------
        if RE_DIV_OPEN.match(line):
            j = i + 1
            while j < n and not RE_DIV_CLOSE.match(lines[j]):
                j += 1
            if j < n:
                inner = [html.unescape(l) for l in lines[i + 1:j]]
                out.extend(inner)
                actions.append({"kind": "unwrap-div", "start": i + 1, "end": j + 1,
                                "type": "div.mineru", "removed": 2,
                                "sample": sample_of(["", *inner])})
                i = swallow_extra_blanks(j + 1)
                continue

        out.append(line)
        i += 1

    return out, actions


def scan_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--apply", action="store_true", help="真正写盘（默认只干跑）")
    ap.add_argument("--undo", action="store_true", help="从最近一次备份整体还原")
    ap.add_argument("--keep", default=None, help="例外清单文件路径")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    if not SCAN_DIR.is_dir():
        print(f"[×] 找不到扫描目录：{SCAN_DIR}")
        return 2

    # ---------- undo ----------
    if args.undo:
        if not BACKUP_ROOT.is_dir():
            print(f"[×] 没有备份目录：{BACKUP_ROOT}")
            return 2
        runs = sorted([d for d in BACKUP_ROOT.iterdir() if d.is_dir()])
        if not runs:
            print("[×] 备份目录是空的，没得还原。")
            return 2
        latest = runs[-1]
        cnt = 0
        for src in latest.rglob("*.md"):
            dst = KB_ROOT / src.relative_to(latest)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            cnt += 1
            print(f"  ← 还原 {dst.relative_to(KB_ROOT)}")
        print(f"\n[√] 已从 {latest} 还原 {cnt} 个文件。")
        print("    接着请在 Memoria 里点一次「构建」，让清单与指纹跟上。")
        return 0

    keep_path = Path(args.keep) if args.keep else (SCRIPT_DIR / "keep.txt")
    keep, force = load_keep(keep_path if keep_path.exists() else None)
    if keep_path.exists():
        print(f"[i] 读到例外清单：{keep_path.name}（保留 {sum(len(v) for v in keep.values())} 处 /"
              f" 强制删除 {sum(len(v) for v in force.values())} 处）\n")

    files = sorted(SCAN_DIR.rglob("*.md"))
    if not files:
        print(f"[×] {SCAN_DIR} 下没有 .md")
        return 2

    plans: list[tuple[Path, list[str], list[str], list[dict]]] = []
    for path in files:
        rel = path.relative_to(KB_ROOT).as_posix()
        text = scan_text(path)
        lines = text.split("\n")
        new_lines, actions = analyze(lines, keep.get(rel, set()), force.get(rel, set()))
        if new_lines != lines:
            plans.append((path, lines, new_lines, actions))

    # ---------- 报告 ----------
    print("=" * 78)
    print("PDF 解析残留清理 —— " + ("干跑报告（未改动任何文件）" if not args.apply else "应用结果"))
    print("=" * 78)

    tot_drop = tot_unwrap = tot_div = tot_keep = tot_bad = 0
    removed_lines = 0
    for path, lines, new_lines, actions in plans:
        rel = path.relative_to(KB_ROOT).as_posix()
        drops = [a for a in actions if a["kind"] == "drop"]
        unwraps = [a for a in actions if a["kind"] == "unwrap"]
        divs = [a for a in actions if a["kind"] == "unwrap-div"]
        keeps = [a for a in actions if a["kind"] == "keep"]
        bads = [a for a in actions if a["kind"] == "unbalanced"]
        gone = len(lines) - len(new_lines)
        removed_lines += gone
        tot_drop += len(drops); tot_unwrap += len(unwraps)
        tot_div += len(divs); tot_keep += len(keeps); tot_bad += len(bads)

        print(f"\n▌{rel}   （{len(lines)} 行 -> {len(new_lines)} 行，净减 {gone} 行）")
        if drops:
            print(f"  ● 整块删除 {len(drops)} 处 / {sum(a['removed'] for a in drops)} 行")
            for a in drops:
                print(f"      L{a['start']}-{a['end']:<5} [{a['type']:<14}] {a['sample']}")
        if unwraps:
            print(f"  ○ 拆壳保留 mermaid {len(unwraps)} 处 / 去掉 {sum(a['removed'] for a in unwraps)} 行外壳")
            for a in unwraps:
                print(f"      L{a['start']}-{a['end']:<5} [{a['type']:<14}] {a['sample']}")
        if divs:
            print(f"  ◇ 拆 div 壳 {len(divs)} 处")
            for a in divs:
                print(f"      L{a['start']}-{a['end']:<5} [{a['type']:<14}] {a['sample']}")
        if keeps:
            print(f"  · 按例外清单跳过 {len(keeps)} 处")
            for a in keeps:
                print(f"      L{a['start']}-{a['end']:<5} [{a['type']:<14}] {a['sample']}")
        if bads:
            print(f"  ! <details> 未闭合 {len(bads)} 处（已原样保留，请人工看）")
            for a in bads:
                print(f"      L{a['start']}")

    print("\n" + "=" * 78)
    print(f"合计：整块删除 {tot_drop} 处 | 拆壳保留 mermaid {tot_unwrap} 处 | 拆 div {tot_div} 处"
          f" | 跳过 {tot_keep} 处 | 未闭合 {tot_bad} 处")
    print(f"     净减少 {removed_lines} 行；涉及 {len(plans)} 篇文档")
    print("=" * 78)

    # ---------- 残留复查 ----------
    print("\n清理后残留扫描（应只剩 mermaid 外壳已拆净）：")
    residue = 0
    for path, _, new_lines, _ in plans:
        rel = path.relative_to(KB_ROOT).as_posix()
        for no, line in enumerate(new_lines, 1):
            s = line.strip()
            if s.startswith("<") or "mineru" in s:
                residue += 1
                if residue <= 40:
                    print(f"  {rel}:{no}  {s[:100]}")
    print(f"  共 {residue} 处残留" + ("（无）" if residue == 0 else ""))

    if not args.apply:
        print("\n以上是干跑。确认无误后，用同一条命令加 --apply 落盘：")
        print("    python .memoria/agent/scratch/clean_ocr.py --apply")
        print("（改前会把每篇原文完整备份到 "
              f"{BACKUP_ROOT.relative_to(KB_ROOT).as_posix()}/<时间戳>/）")
        return 0

    # ---------- 落盘 ----------
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = BACKUP_ROOT / stamp
    for path, lines, new_lines, _ in plans:
        dst = backup_dir / path.relative_to(KB_ROOT)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dst)
        path.write_text("\n".join(new_lines), encoding="utf-8")
    print(f"\n[√] 已写入 {len(plans)} 篇；原文备份在 {backup_dir}")
    if not backup_dir.exists():
        print("[i] 本次没有改动，未生成备份。")
    print("   回退：python .memoria/agent/scratch/clean_ocr.py --undo")
    print("   接着请在 Memoria 里点一次「构建」，让清单与指纹跟上。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
