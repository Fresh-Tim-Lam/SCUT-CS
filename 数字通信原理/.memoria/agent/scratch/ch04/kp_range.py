# -*- coding: utf-8 -*-
"""输出 img/ch04-信息论基础.md 中每个 ## / ### 标题的行号，以及该节最后一个非空行的行号。"""
import re

P = r'img/ch04-信息论基础.md'
lines = open(P, encoding='utf-8').read().split('\n')
heads = []
for i, l in enumerate(lines, 1):
    if re.match(r'^#{2,3} ', l) and ('4.' in l or l.startswith('## 第4章')):
        heads.append((i, l.strip('# ').strip()))

for k, (ln, txt) in enumerate(heads):
    nxt = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
    end = nxt - 1
    while end > ln and not lines[end - 1].strip():
        end -= 1
    print('%d\t%d\t%s' % (ln, end, txt))
