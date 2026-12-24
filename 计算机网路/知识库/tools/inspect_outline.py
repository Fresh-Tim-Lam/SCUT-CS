# -*- coding: utf-8 -*-
"""扫描教材 md 的标题结构与内容规模，输出 outline 报告。"""
import io, re, os, glob, json, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'D:\AAA_Courses\计算机网路\教材'
HEAD = re.compile(r'^(#{1,4})\s+(.*?)\s*$')
NUM = re.compile(r'^(\d+(?:\.\d+)*)\s*(.*)$')
META = re.compile(r'(本章小结|客观题|习题|练习|实验|参考文献|跋|目录)')

def parse_chapter(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    heads = []
    for i, l in enumerate(lines):
        m = HEAD.match(l)
        if m:
            heads.append((i, len(m.group(1)), m.group(2).strip()))
    ch = int(re.search(r'第(\d+)章', os.path.basename(path)).group(1))
    sections = []
    cur_sec = None
    cur_sub = None
    for idx, (ln, lvl, title) in enumerate(heads):
        nxt = heads[idx + 1][0] if idx + 1 < len(heads) else len(lines)
        nm = NUM.match(title)
        num = nm.group(1) if nm else None
        name = (nm.group(2) if nm else title).strip()
        if lvl == 1 and num and len(num.split('.')) == 2 and not META.search(title):
            cur_sec = {'num': num, 'sec_title': title, 'name': name, 'line': ln, 'preamble_end': None,
                       'subs': [], 'end': nxt}
            sections.append(cur_sec)
            cur_sub = None
        elif lvl == 2 and num and len(num.split('.')) == 3 and cur_sec and not META.search(title):
            cur_sec['subs'].append({'num': num, 'sec_title': title, 'name': name, 'line': ln, 'end': nxt})
            cur_sub = None
        elif lvl == 1 and cur_sec:
            # 下一个非数字节（小结/习题/下一章）→ 本章结束
            cur_sec['end'] = ln
            cur_sec = None
    # 计算各节 preamble 与子节 end（到下一个同级或更高级标题）
    out = {'ch': ch, 'file': os.path.basename(path), 'lines': len(lines), 'sections': []}
    for s in sections:
        sibs = []
        first_child_line = s['subs'][0]['line'] if s['subs'] else s['end']
        s['first_child_line'] = first_child_line
        # 节导语：标题行之后到第一个子节/结束，去掉空行
        pre = [l for l in lines[s['line'] + 1:first_child_line] if l.strip()]
        s['preamble_lines'] = len(pre)
        s['preamble_chars'] = sum(len(x) for x in pre)
        subs_out = []
        for j, sub in enumerate(s['subs']):
            end = s['subs'][j + 1]['line'] if j + 1 < len(s['subs']) else s['end']
            body = lines[sub['line'] + 1:end]
            text = '\n'.join(body).strip()
            subs_out.append({'num': sub['num'], 'title': sub['sec_title'], 'name': sub['name'],
                             'line': sub['line'] + 1, 'end_line': end, 'chars': len(text),
                             'imgs': sum(1 for b in body if '](' in b and '.memoria/images' in b),
                             'has_children': any(HEAD.match(b) and len(HEAD.match(b).group(1)) >= 3 for b in body)})
        out['sections'].append({'num': s['num'], 'title': s['sec_title'], 'name': s['name'],
                                'line': s['line'] + 1, 'end_line': s['end'],
                                'preamble_chars': s['preamble_chars'], 'subs': subs_out})
    return out

if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(BASE, '0[1-9]_第*章.md')))
    chapters = [parse_chapter(f) for f in files]
    json.dump(chapters, io.open(os.path.join(os.path.dirname(__file__), 'outline.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    total_subs = 0
    for c in chapters:
        n_sub = sum(len(s['subs']) for s in c['sections'])
        no_sub = [s['num'] for s in c['sections'] if not s['subs']]
        orphan = []
        for s in c['sections']:
            for sub in s['subs']:
                if sub['chars'] < 80: orphan.append((sub['num'], sub['chars']))
        total_subs += n_sub
        print('CH%d sections=%d subs=%d nosub=%s tiny=%s' % (c['ch'], len(c['sections']), n_sub, no_sub, orphan[:6]))
        for s in c['sections']:
            if s['preamble_chars'] > 120:
                print('    preamble %s chars=%d' % (s['num'], s['preamble_chars']))
    print('total subs', total_subs)

    # 抽查教材片段
    for fn, a, b in [('05_第5章.md', 1, 40)]:
        lines = io.open(os.path.join(BASE, fn), encoding='utf-8').read().splitlines()
        print('--- sample', fn, a, b)
        for l in lines[a:b]:
            print(l[:160])
