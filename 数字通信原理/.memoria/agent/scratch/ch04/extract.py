# -*- coding: utf-8 -*-
"""把 ch04 课件 PDF 还原成「视觉顺序」文本：
   - 正文行：按 y 聚类、x 排序
   - MathType 公式：按字符 bbox 重组，用 ^{} / _{} 标出上标/下标
   - Symbol 字体私有区 -> Unicode 数学符号
   - 剔除页眉(章名)、页脚(页码)、页内小标题行单独标注
输出：.memoria/agent/scratch/ch04/pages.txt（可直接给人读）
"""
import fitz, os, json, collections

SRC = r'.memoria/agent/attachments/resources/5a8a77a1-ch04-信息论基础-2026F.pdf'
OUTDIR = r'.memoria/agent/scratch/ch04'

SYM = {
    0xf020: ' ', 0xf028: '(', 0xf029: ')', 0xf02d: '−', 0xf03d: '=', 0xf05b: '[',
    0xf05d: ']', 0xf07b: '{', 0xf07d: '}', 0xf02b: '+', 0xf03c: '<', 0xf03e: '>',
    0xf0a3: '≤', 0xf0b3: '≥', 0xf0b9: '≠', 0xf0bb: '≈', 0xf0b4: '×', 0xf0b8: '÷',
    0xf0b1: '±', 0xf0a5: '∞', 0xf0ce: '∈', 0xf0cf: '∉', 0xf0bc: '…', 0xf0c7: '∩',
    0xf0c8: '∪', 0xf0c6: '∅', 0xf0e5: '∑', 0xf0d5: '∏', 0xf0f2: '∫', 0xf0d6: '√',
    0xf0d7: '⋅', 0xf0b6: '∂', 0xf0d1: '∇', 0xf0b7: '•', 0xf0ae: '→', 0xf0ac: '←',
    0xf0de: '⇒', 0xf0db: '⇔', 0xf0a2: '′', 0xf0d8: '¬', 0xf0d9: '∧', 0xf0da: '∨',
    0xf0ba: '≡', 0xf0b5: '∝', 0xf0c5: '⊕', 0xf0a4: '/', 0xf0b0: '°', 0xf0bd: '|',
    0xf0be: '|', 0xf0a7: '♦', 0xf0e6: '√', 0xf0eb: '⇐', 0xf0e0: '∠', 0xf0f3: '∫',
}


def conv(ch):
    o = ord(ch)
    if 0xf000 <= o <= 0xf0ff:
        return SYM.get(o, '<?%04x>' % o)
    return ch


def is_math(font):
    f = font.lower()
    return ('times' in f) or ('symbol' in f) or ('cambria' in f) or ('math' in f)


def bullet(font):
    return 'wingdings' in font.lower()


def page_lines(page):
    H = page.rect.height
    spans = []
    d = page.get_text('dict')
    for b in d['blocks']:
        if b.get('type') != 0:
            continue
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text']
                if not t.strip():
                    continue
                spans.append({
                    't': t, 'x': s['bbox'][0], 'y': s['origin'][1],
                    'x1': s['bbox'][2], 'font': s['font'], 'sz': s['size'],
                })
    # 剔除页眉页脚
    kept = []
    for s in spans:
        if s['y'] < H * 0.055 or s['y'] > H * 0.905:
            continue
        kept.append(s)
    kept.sort(key=lambda s: (s['y'], s['x']))
    # 按基线聚类成行
    lines = []
    for s in kept:
        if lines and abs(s['y'] - lines[-1]['ref']) <= 5.0:
            lines[-1]['items'].append(s)
        else:
            lines.append({'ref': s['y'], 'items': [s]})
    out = []
    for ln in lines:
        items = sorted(ln['items'], key=lambda s: s['x'])
        base = collections.Counter(round(s['y']) for s in items).most_common(1)[0][0]
        ismath = sum(1 for s in items if is_math(s['font'])) >= max(1, len(items) // 2)
        buf = ''
        prev = None
        for s in items:
            t = ''.join(conv(c) for c in s['t'])
            if bullet(s['font']):
                t = '- '
                buf = ''
            dy = s['y'] - base
            sup = (dy < -3.0 and s['sz'] < 18)
            sub = (dy > 3.0 and s['sz'] < 18)
            if prev is not None and s['x'] - prev > 2.0 and buf and not buf.endswith((' ', '{')):
                buf += ' '
            if sup:
                buf += '^{' + t.strip() + '}'
            elif sub:
                buf += '_{' + t.strip() + '}'
            else:
                buf += t
            prev = s['x1']
        txt = ' '.join(buf.split()) if not ismath else buf
        if not txt.strip():
            continue
        out.append({'y': round(ln['ref'], 1), 't': txt, 'math': ismath})
    return out, H


d = fitz.open(SRC)
chunks = []
meta = []
for i in range(d.page_count):
    p = d[i]
    lines, H = page_lines(p)
    title = ''
    body = []
    for ln in lines:
        if ln['y'] < H * 0.14 and not ln['math'] and len(ln['t']) < 40 and not title:
            title = ln['t'].lstrip('- ')
            continue
        body.append(ln['t'])
    nimg = len(p.get_images(full=True))
    ndrw = len(p.get_drawings())
    meta.append({'page': i + 1, 'title': title, 'chars': sum(len(b) for b in body),
                 'imgs': nimg, 'drawings': ndrw})
    chunks.append('=== p%d 【%s】%s ===\n' % (i + 1, title, '  [图%d/绘%d]' % (nimg, ndrw) if (nimg or ndrw) else ''))
    chunks.append('\n'.join(body) + '\n')

os.makedirs(OUTDIR, exist_ok=True)
with open(os.path.join(OUTDIR, 'pages.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(chunks))
with open(os.path.join(OUTDIR, 'meta.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=1)

# 疑似「以图为主」的页（字少、图形多）
cand = [m for m in meta if m['chars'] < 120 and (m['drawings'] > 3 or m['imgs'] > 0)]
print('pages', d.page_count, 'chars', sum(len(c) for c in chunks))
print('figure-ish pages:', ', '.join(str(m['page']) for m in cand))
