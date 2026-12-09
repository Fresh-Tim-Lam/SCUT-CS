# -*- coding: utf-8 -*-
"""对比多个知识库的「知识点覆盖度 + 图谱互联程度」，用于判断哪本书值得全书建 KP。

输出指标：
  覆盖   md 文档数 / 有 sidecar 的文档数 / KP 总数 / range 定位失败的 KP
  图谱   节点 / 边 / 边类型 / 跨文件边 / 孤立节点 / 连通分量 / 最大分量占比 / 平均度
  潜力   正文里的 [[wikilink]] 数、sidecar 里已登记 links 与 pool
"""
import json
import os
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOTS = [r"D:\AAA_Courses\软件工程概论", r"D:\AAA_Courses\计算机图形学",
         r"D:\AAA_Courses\现代操作系统"]
SKIP = {".memoria", ".git", "__pycache__"}
WIKI = re.compile(r"\[\[([^\]]+)\]\]")


def md_files(root):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP and not d.startswith("_")]
        for fn in filenames:
            if fn.endswith(".md"):
                out.append(os.path.join(dirpath, fn))
    return out


def load_yaml(p):
    try:
        import yaml
        return yaml.safe_load(open(p, encoding="utf-8")) or {}
    except Exception:
        return {}


def analyze(root):
    name = os.path.basename(root)
    mds = md_files(root)
    total_chars = 0
    wiki = 0
    for p in mds:
        t = open(p, encoding="utf-8", errors="replace").read()
        total_chars += len(t)
        wiki += len(WIKI.findall(t))

    sc_root = os.path.join(root, ".memoria", "sidecars")
    scs = []
    if os.path.isdir(sc_root):
        for dirpath, _, filenames in os.walk(sc_root):
            for fn in filenames:
                if fn.endswith(".memoria.yaml"):
                    scs.append(os.path.join(dirpath, fn))

    kp_total = 0
    kp_files = set()
    links_total = 0
    pool_total = 0
    for p in scs:
        d = load_yaml(p)
        kps = d.get("knowledge_points") or []
        if kps:
            kp_total += len(kps)
            rel = os.path.relpath(p, sc_root)[:-len(".memoria.yaml")].replace("\\", "/")
            kp_files.add(rel)
        links = d.get("links") or []
        links_total += len(links)
        pool_total += len(d.get("pool") or [])

    gpath = os.path.join(root, ".memoria", "build", "graph.json")
    nodes, edges = [], []
    if os.path.exists(gpath):
        g = json.load(open(gpath, encoding="utf-8"))
        nodes = g.get("nodes") or []
        edges = g.get("edges") or []

    # 建图统计
    ids = set(n["id"] for n in nodes)
    node_file = {n["id"]: n.get("file", "") for n in nodes}
    undirected = {i: set() for i in ids}
    cross = 0
    etype = Counter()
    for e in edges:
        s = e.get("source_id")
        tg = e.get("targets") or []
        etype[e.get("type", "?")] += 1
        for t in tg:
            if t in ids:
                undirected[s].add(t)
                undirected[t].add(s)
            if node_file.get(s) and node_file.get(t) and node_file.get(s) != node_file.get(t):
                cross += 1

    n_nodes = len(ids)
    deg = [len(v) for v in undirected.values()] if n_nodes else []
    isolated = sum(1 for d in deg if d == 0)
    avg_deg = (sum(deg) / n_nodes) if n_nodes else 0

    # 连通分量
    seen, comps = set(), []
    for i in undirected:
        if i in seen:
            continue
        stack, comp = [i], 0
        seen.add(i)
        while stack:
            cur = stack.pop()
            comp += 1
            for nb in undirected[cur]:
                if nb not in seen:
                    seen.add(nb)
                    stack.append(nb)
        comps.append(comp)
    comps.sort(reverse=True)
    largest = comps[0] if comps else 0

    failed = 0
    for n in nodes:
        if n.get("range_ok") is False:
            failed += 1

    return {
        "kb": name, "md": len(mds), "chars": total_chars, "wiki": wiki,
        "sc": len(scs), "kp_files": len(kp_files), "kp": kp_total,
        "links": links_total, "pool": pool_total,
        "nodes": n_nodes, "edges": len(edges), "etype": dict(etype),
        "cross": cross, "isolated": isolated, "comps": len(comps),
        "largest": largest, "avg_deg": round(avg_deg, 2), "failed": failed,
    }


def candidate_names(root, mds, sc_root):
    """候选 KP 名：优先取 sidecar 的 KP 名；没有 sidecar 的库退化为正文 ##/### 标题。"""
    names, src = [], "sidecar"
    if os.path.isdir(sc_root):
        for dirpath, _, filenames in os.walk(sc_root):
            for fn in filenames:
                if fn.endswith(".memoria.yaml"):
                    d = load_yaml(os.path.join(dirpath, fn))
                    for kp in (d.get("knowledge_points") or []):
                        if kp.get("name"):
                            names.append(kp["name"].strip())
    if not names:
        src = "正文标题"
        HEAD = re.compile(r"^#{2,3}\s+(.+?)\s*$")
        for p in mds:
            for line in open(p, encoding="utf-8", errors="replace"):
                m = HEAD.match(line)
                if m:
                    names.append(m.group(1).strip())
    return sorted(set(n for n in names if 3 <= len(n) <= 24)), src


def cross_potential(root, mds, names):
    """跨文档交叉引用潜力：某个候选 KP 名出现在 >=2 个不同文档里，即一次可建的跨文件边机会。"""
    texts = {}
    for i, p in enumerate(mds):
        texts[i] = open(p, encoding="utf-8", errors="replace").read()
    hits, edges = 0, 0
    for n in names:
        docs = [i for i, t in texts.items() if n in t]
        if len(docs) >= 2:
            hits += 1
            edges += len(docs) - 1
    return hits, edges


def heading_names(mds):
    """统一口径：只取正文 ## / ### 标题作为候选 KP 名。"""
    HEAD = re.compile(r"^#{2,3}\s+(.+?)\s*$")
    names = []
    for p in mds:
        for line in open(p, encoding="utf-8", errors="replace"):
            m = HEAD.match(line)
            if m:
                names.append(m.group(1).strip())
    return sorted(set(n for n in names if 3 <= len(n) <= 24))


def wiki_targets(root, mds):
    """统计正文 [[...]] 的目标名，并检查该目标是否在正文标题里存在（否则无法生成边）。"""
    HEAD = re.compile(r"^#{2,3}\s+(.+?)\s*$")
    heads = set()
    targets = Counter()
    for p in mds:
        for line in open(p, encoding="utf-8", errors="replace"):
            m = HEAD.match(line)
            if m:
                heads.add(m.group(1).strip())
            for t in WIKI.findall(line):
                targets[t.strip()] += 1
    resolvable = sum(c for t, c in targets.items() if t in heads)
    return targets, heads, resolvable


def main():
    rows = [analyze(r) for r in ROOTS]
    for r, root in zip(rows, ROOTS):
        mds = md_files(root)
        sc_root = os.path.join(root, ".memoria", "sidecars")
        names, src = candidate_names(root, mds, sc_root)
        h, e = cross_potential(root, mds, names)
        hn = heading_names(mds)
        h2, e2 = cross_potential(root, mds, hn)
        r.update({"cand": len(names), "cand_src": src, "cross_names": h, "cross_edges": e,
                  "hcand": len(hn), "hcross": h2, "hedges": e2})

    print("=" * 96)
    print(f"{'知识库':<12}{'md':>4}{'字符':>10}{'sidecar':>9}{'有KP文档':>9}{'KP数':>7}"
          f"{'[[链接]]':>9}{'已登记links':>11}{'pool':>6}")
    for r in rows:
        print(f"{r['kb']:<12}{r['md']:>4}{r['chars']:>10}{r['sc']:>9}{r['kp_files']:>9}"
              f"{r['kp']:>7}{r['wiki']:>9}{r['links']:>11}{r['pool']:>6}")
    print("=" * 96)
    print(f"{'知识库':<12}{'节点':>6}{'边':>5}{'边类型':>22}{'跨文件边':>9}{'孤立':>6}"
          f"{'分量':>6}{'最大分量':>9}{'平均度':>8}{'定位失败':>9}")
    for r in rows:
        print(f"{r['kb']:<12}{r['nodes']:>6}{r['edges']:>5}{str(r['etype']):>22}"
              f"{r['cross']:>9}{r['isolated']:>6}{r['comps']:>6}{r['largest']:>9}"
              f"{r['avg_deg']:>8}{r['failed']:>9}")
    print("=" * 96)
    print(f"{'知识库':<12}{'候选KP名':>9}{'候选来源':>10}{'跨文档出现':>11}{'可建跨文件边':>13}")
    for r in rows:
        print(f"{r['kb']:<12}{r['cand']:>9}{r['cand_src']:>10}"
              f"{r['cross_names']:>11}{r['cross_edges']:>13}")
    print("=" * 96)
    print(f"{'知识库':<12}{'统一标题候选':>13}{'跨文档出现':>11}{'可建跨文件边':>13}{'边/候选':>9}")
    for r in rows:
        per = round(r["hedges"] / r["hcand"], 2) if r["hcand"] else 0
        print(f"{r['kb']:<12}{r['hcand']:>13}{r['hcross']:>11}{r['hedges']:>13}{per:>9}")

    print("\n--- 正文 [[wikilink]] 目标及其可解析性 ---")
    for r, root in zip(rows, ROOTS):
        if not r["wiki"]:
            continue
        targets, heads, resolvable = wiki_targets(root, md_files(root))
        print(f"{r['kb']}: 共 {r['wiki']} 处，去重目标 {len(targets)} 个，"
              f"其中能在正文标题中找到的 {resolvable} 处；标题总数 {len(heads)}")
        for t, c in targets.most_common(12):
            print(f"    {t}  ×{c}   {'✓ 标题中存在' if t in heads else '✗ 无对应标题'}")


if __name__ == "__main__":
    main()
