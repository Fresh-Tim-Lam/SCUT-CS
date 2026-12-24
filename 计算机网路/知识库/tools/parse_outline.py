# -*- coding: utf-8 -*-
"""正确解析教材 md 的章节/小节结构（忽略代码围栏内的伪标题）。"""
import io, re, os, glob, json, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'D:\AAA_Courses\计算机网路\教材'
HEAD = re.compile(r'^(#{1,4})\s+(.*?)\s*$')
NUM = re.compile(r'^(\d+(?:\.\d+)*)(?:\s+(.*))?$')
META = re.compile(r'(本章小结|客观题|习题|练习|实验|参考文献|跋|目录)')

def scan_heads(lines):
    heads = []
    in_fence = False
    for i, l in enumerate(lines):
        if l.strip().startswith('```'):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEAD.match(l)
        if m:
            heads.append({'line': i, 'level': len(m.group(1)), 'raw': m.group(2).strip()})
    return heads

def parse_chapter(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    ch = int(re.search(r'第(\d+)章', os.path.basename(path)).group(1))
    heads = scan_heads(lines)
    # 找到下一级标题的辅助
    def next_leq(idx, max_level, limit=None):
        for j in range(idx + 1, len(heads)):
            if heads[j]['level'] <= max_level:
                return heads[j]['line']
        return limit if limit is not None else len(lines)

    # 章内容结束：下一个未知 "# 物理层" 之类不算，直到文件尾
    sections = []
    cur = None
    for idx, h in enumerate(heads):
        nm = NUM.match(h['raw'])
        num = nm.group(1) if nm else None
        name = (nm.group(2) or '').strip() if nm else ''
        if h['level'] == 1:
            if num and len(num.split('.')) == 2 and not META.search(h['raw']):
                cur = {'num': num, 'title': h['raw'], 'name': name, 'line': h['line'], 'head_idx': idx, 'subs': []}
                sections.append(cur)
            else:
                cur = None
        elif h['level'] == 2 and num and len(num.split('.')) == 3 and cur is not None and not META.search(h['raw']):
            cur['subs'].append({'num': num, 'title': h['raw'], 'name': name, 'line': h['line'], 'head_idx': idx})
    out_secs = []
    for s in sections:
        s_end = next_leq(s['head_idx'], 1)
        subs = []
        for j, sub in enumerate(s['subs']):
            sub_end = next_leq(sub['head_idx'], 2, s_end)
            body = lines[sub['line'] + 1:sub_end]
            text = '\n'.join(body).strip()
            subs.append({'num': sub['num'], 'title': sub['title'], 'name': sub['name'],
                         'line': sub['line'] + 1, 'end_line': sub_end, 'start_line': sub['line'] + 1,
                         'chars': len(text), 'imgs': sum(1 for b in body if '.memoria/images/' in b),
                         'preview': text[:120].replace('\n', ' ')})
        first = subs[0]['line'] - 1 if subs else s_end
        pre_body = lines[s['line'] + 1:first]
        pre_text = '\n'.join(pre_body).strip()
        out_secs.append({'num': s['num'], 'title': s['title'], 'name': s['name'],
                         'line': s['line'] + 1, 'end_line': s_end,
                         'preamble_chars': len(pre_text), 'preamble_imgs': sum(1 for b in pre_body if '.memoria/images/' in b),
                         'preamble_preview': pre_text[:260].replace('\n', ' '), 'subs': subs})
    return {'ch': ch, 'file': os.path.basename(path), 'lines': len(lines), 'sections': out_secs}

if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(BASE, '0[1-9]_第*章.md')))
    chapters = [parse_chapter(f) for f in files]
    json.dump(chapters, io.open(os.path.join(os.path.dirname(__file__), 'outline_fixed.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    total_sub = 0
    for c in chapters:
        n_sub = sum(len(s['subs']) for s in c['sections'])
        total_sub += n_sub
        print('CH%d sec=%d sub=%d nosub=%s' % (c['ch'], len(c['sections']), n_sub,
              [s['num'] for s in c['sections'] if not s['subs']]))
        for s in c['sections']:
            tiny = [sub['num'] for sub in s['subs'] if sub['chars'] < 120]
            if tiny: print('  tiny', tiny)
            if s['preamble_chars'] > 700:
                print('  PREAMBLE %s chars=%d imgs=%d :: %s' % (s['num'], s['preamble_chars'], s['preamble_imgs'], s['preamble_preview'][:150]))
    print('total subs', total_sub)
