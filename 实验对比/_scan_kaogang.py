import json, re
from pathlib import Path

J = Path(r"D:\AAA_Courses\实验对比\_transcript_chunks.jsonl")
items = [json.loads(l) for l in J.read_text(encoding="utf-8").splitlines() if l.strip()]

kws = ["考纲", "大纲", "考试", "期末", "重点", "考点", "题型", "分值", "大题",
       "闭卷", "开卷", "复习", "平时分", "占比", "成绩", "满分", "考核", "结课", "题目", "必考"]

pat = re.compile("|".join(kws))
for it in items:
    t = it["text"]
    if pat.search(t):
        # 把每个关键词的上下文打印
        starts = [m.start() for m in pat.finditer(t)]
        # 合并重叠窗口
        spans = []
        for s in starts:
            a, b = max(0, s - 60), min(len(t), s + 80)
            if spans and a <= spans[-1][1]:
                spans[-1] = (spans[-1][0], max(spans[-1][1], b))
            else:
                spans.append((a, b))
        seg = " ... ".join(t[a:b] for a, b in spans)
        print(f"[chunk {it['index']} {it['start_sec']}s-{it['end_sec']}s] {seg}")
        print()
