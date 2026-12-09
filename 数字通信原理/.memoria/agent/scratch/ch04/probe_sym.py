# -*- coding: utf-8 -*-
"""列出 PDF 中所有 Symbol 字体私有区字符码 + 出现频次 + 上下文，用于确定映射表。"""
import fitz, collections

SRC = r'.memoria/agent/attachments/resources/5a8a77a1-ch04-信息论基础-2026F.pdf'
d = fitz.open(SRC)
cnt = collections.Counter()
ctx = collections.defaultdict(list)

for pno in range(d.page_count):
    p = d[pno]
    spans = []
    for b in p.get_text('dict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].strip():
                    spans.append(s)
    spans.sort(key=lambda s: (s['bbox'][1], s['bbox'][0]))
    for i, s in enumerate(spans):
        codes = [ord(c) for c in s['text'] if 0xf000 <= ord(c) <= 0xf0ff]
        if not codes:
            continue
        for o in set(codes):
            cnt[o] += s['text'].count(chr(o))
        if len(ctx[codes[0]]) < 3:
            pre = ''.join(x['text'] for x in spans[max(0, i - 2):i])[-18:]
            post = ''.join(x['text'] for x in spans[i + 1:i + 3])[:18]
            ctx[codes[0]].append('p%d [%s] <%s> [%s]' % (pno + 1, pre, s['text'][:12], post))

for o, n in cnt.most_common():
    print('0x%04x  n=%-4d  %s' % (o, n, ' || '.join(ctx[o][:2])))
