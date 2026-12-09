# -*- coding: utf-8 -*-
"""ch04 PDF -> 视觉顺序文本（字符级）。输出 pages2.txt"""
import fitz, os, json, collections

SRC = r'.memoria/agent/attachments/resources/5a8a77a1-ch04-信息论基础-2026F.pdf'
OUT = r'.memoria/agent/scratch/ch04/pages2.txt'

SYM = {
    0x20: ' ', 0x22: '∀', 0x24: '∃', 0x27: '∋', 0x2A: '∗', 0x2D: '−', 0x40: '≅',
    0x5C: '∴', 0x5E: '⊥', 0x60: '‾', 0x7E: '~',
    0x44: 'Δ', 0x46: 'Φ', 0x47: 'Γ', 0x4C: '⋯', 0x51: 'Θ', 0x53: 'Σ', 0x57: 'Ω',
    0x61: 'α', 0x62: 'β', 0x63: 'χ', 0x64: 'δ', 0x65: 'ε', 0x66: 'φ', 0x67: 'γ',
    0x68: 'η', 0x69: 'ι', 0x6A: 'ϕ', 0x6B: 'κ', 0x6C: 'λ', 0x6D: 'μ', 0x6E: 'ν',
    0x6F: 'ο', 0x70: 'π', 0x71: 'θ', 0x72: 'ρ', 0x73: 'σ', 0x74: 'τ', 0x75: 'υ',
    0x76: 'ϖ', 0x77: 'ω', 0x78: 'ξ', 0x79: 'ψ', 0x7A: 'ζ',
    0xA2: '′', 0xA3: '≤', 0xA4: '/', 0xA5: '∞', 0xA6: 'ƒ', 0xA7: '♦', 0xAB: '↔',
    0xAD: '↕', 0xAE: '→', 0xAF: '↓', 0xB0: '°', 0xB1: '±', 0xB3: '≥', 0xB4: '×',
    0xB5: '∝', 0xB6: '∂', 0xB7: '•', 0xB8: '÷', 0xB9: '≠', 0xBA: '≡', 0xBB: '≈',
    0xBC: '…', 0xBD: '|', 0xC5: '⊕', 0xC6: '∅', 0xC7: '∩', 0xC8: '∪',
    0xCE: '∈', 0xCF: '∉', 0xD1: '∇', 0xD5: '∏', 0xD6: '√', 0xD7: '⋅', 0xD8: '¬',
    0xD9: '∧', 0xDA: '∨', 0xE0: '∠', 0xE5: '∑', 0xF2: '∫', 0xF3: '∫',
    0xE6: '(', 0xE7: '(', 0xE8: '(', 0xE9: '(', 0xEA: '(', 0xEB: '[',
    0xF6: ')', 0xF7: ')', 0xF8: ')', 0xF9: ')', 0xFA: ')', 0xFB: ']',
    0xEC: '{', 0xED: '}', 0xEE: '}', 0xEF: '|', 0xFC: '{', 0xFD: '}', 0xFE: '}',
}
DECO = {0xF072, 0xF0BE}


def conv(ch):
    o = ord(ch)
    if o in DECO:
        return ''
    if 0xF020 <= o <= 0xF0FF:
        k = o - 0xF000
        if k in SYM:
            return SYM[k]
        if 0x20 <= k <= 0x7E:
            return chr(k)
        return '<%02x>' % k
    return ch


def is_math(f):
    f = f.lower()
    return ('times' in f) or ('symbol' in f) or ('cambria' in f)


d = fitz.open(SRC)
out, meta = [], []
for pno in range(d.page_count):
    p = d[pno]
    H = p.rect.height
    chars = []
    for b in p.get_text('rawdict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    if not c['c'].strip(' \t'):
                        continue
                    y = c['origin'][1]
                    if y < H * 0.055 or y > H * 0.905:
                        continue
                    chars.append({'c': c['c'], 'x': c['bbox'][0], 'x1': c['bbox'][2],
                                  'y': y, 'sz': s['size'], 'font': s['font']})
    chars.sort(key=lambda c: (round(c['y'], 1), c['x']))
    rows = []
    for c in chars:
        if rows and abs(c['y'] - rows[-1]['ref']) <= 4.0:
            rows[-1]['cs'].append(c)
        else:
            rows.append({'ref': c['y'], 'cs': [c]})
    body, title = [], ''
    for r in rows:
        cs = sorted(r['cs'], key=lambda c: c['x'])
        if not cs:
            continue
        base = collections.Counter(round(c['y']) for c in cs).most_common(1)[0][0]
        raw = ''.join(c['c'] for c in cs).strip()
        if raw.replace(' ', '') == '第4章信息论基础' or (raw.isdigit() and len(raw) <= 3):
            continue
        buf, prev = '', None
        mathy = sum(1 for c in cs if is_math(c['font'])) >= max(1, len(cs) // 2)
        for c in cs:
            if 'wingdings' in c['font'].lower():
                buf += '- '
                prev = None
                continue
            t = conv(c['c'])
            dy = c['y'] - base
            if prev is not None and c['x'] - prev > 1.2:
                buf += ' '
            if dy < -2.5 and c['sz'] < 17:
                buf += '^{' + t + '}'
            elif dy > 2.5 and c['sz'] < 17:
                buf += '_{' + t + '}'
            else:
                buf += t
            prev = c['x1']
        txt = buf if mathy else ' '.join(buf.split())
        if not txt.strip():
            continue
        if not title and r['ref'] < H * 0.14 and len(txt) < 40 and not mathy:
            title = txt.lstrip('- ')
            continue
        body.append(txt)
    meta.append({'page': pno + 1, 'title': title})
    out.append('=== p%d 【%s】 ===\n%s\n' % (pno + 1, title, '\n'.join(body)))

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
with open(OUT.replace('pages2.txt', 'meta2.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False)
print('done', sum(len(x) for x in out))
