# -*- coding: utf-8 -*-
"""从教材 md 抽取 148 个 KP 原文 → source_kps/chN/<id>.md + assets 拷贝 + _meta.json + catalog.md"""
import io, re, os, json, sys, shutil, glob

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ROOT = r'D:\AAA_Courses\计算机网路'
TEXT = os.path.join(ROOT, '教材')
KB = os.path.join(ROOT, '知识库')
OUT = os.path.join(KB, 'source_kps')
ASSETS = os.path.join(KB, 'assets')
IMG_SRC = os.path.join(ROOT, '.memoria', 'images')

CHAPTERS = {
    1: '绪论', 2: '物理层', 3: '数据链路层', 4: '介质访问控制和局域网', 5: '网络层',
    6: '传输层', 7: '应用层', 8: '新型网络', 9: '网络管理和网络安全',
}

STYLE_RE = re.compile(r'\[\[\\([a-zA-Z]+)(?::[^|\]]*)?\|([^\]]*)\]\]')
IMG_RE = re.compile(r'!\[([^\]]*)\]\(<?\.memoria/images/([^) >]+)>?((?:\s+"[^"]*")?)\)')
DETAILS_RE = re.compile(r'<details>.*?</details>', re.S)
COMMENT_RE = re.compile(r'<!--.*?-->', re.S)
HEAD_RE = re.compile(r'^(#{1,4})\s+(.*?)\s*$')


def clean_md(text):
    text = DETAILS_RE.sub('', text)
    text = COMMENT_RE.sub('', text)
    # Memoria 行内样式命令 → 纯显示文字（保留加粗语义可选）
    def repl_style(m):
        kind, content = m.group(1), m.group(2)
        content = content.strip()
        if kind == 'h':
            return '**' + content + '**' if content else ''
        return content
    text = STYLE_RE.sub(repl_style, text)
    # 图片路径改为 assets/
    text = IMG_RE.sub(lambda m: '![%s](assets/%s%s)' % (m.group(1), m.group(2), m.group(3)), text)
    return text


def clean_title(t):
    return STYLE_RE.sub(lambda m: m.group(2).strip(), t).strip()


def scan_heads(lines):
    heads = []
    in_fence = False
    for i, l in enumerate(lines):
        if l.strip().startswith('```'):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEAD_RE.match(l)
        if m:
            heads.append({'line': i, 'level': len(m.group(1)), 'raw': m.group(2).strip()})
    return heads


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(ASSETS, exist_ok=True)
    for d in glob.glob(os.path.join(OUT, 'ch*')):
        if os.path.isdir(d):
            shutil.rmtree(d)
    meta = {'chapters': [], 'kps': [], 'sections': []}
    copied = {}
    missing = set()
    catalog_lines = ['# 计算机网络知识库 · KP 目录（id | 章 | 节 | 标题 | 原文行数）', '']

    for ch in sorted(CHAPTERS):
        fpath = os.path.join(TEXT, '0%d_第%d章.md' % (ch, ch))
        lines = io.open(fpath, encoding='utf-8').read().splitlines()
        heads = scan_heads(lines)
        num_re = re.compile(r'^(\d+(?:\.\d+)*)(?:\s+(.*))?$')
        meta_re = re.compile(r'(本章小结|客观题|习题|练习|参考文献|跋|目录)')

        def next_leq(idx, max_level):
            for j in range(idx + 1, len(heads)):
                if heads[j]['level'] <= max_level:
                    return heads[j]['line']
            return len(lines)

        sections = []
        cur = None
        for idx, h in enumerate(heads):
            m = num_re.match(h['raw'])
            num = m.group(1) if m else None
            name = (m.group(2) or '').strip() if m else ''
            if h['level'] == 1:
                if num and len(num.split('.')) == 2 and not meta_re.search(h['raw']):
                    cur = {'num': num, 'title': clean_title(h['raw']), 'name': clean_title(name),
                           'line': h['line'], 'head_idx': idx, 'subs': []}
                    sections.append(cur)
                else:
                    cur = None
            elif h['level'] == 2 and num and len(num.split('.')) == 3 and cur is not None and not meta_re.search(h['raw']):
                cur['subs'].append({'num': num, 'title': clean_title(h['raw']), 'name': clean_title(name),
                                    'line': h['line'], 'head_idx': idx})

        ch_title = '第%d章 %s' % (ch, CHAPTERS[ch])
        meta['chapters'].append({'no': ch, 'title': ch_title, 'name': CHAPTERS[ch], 'file': os.path.basename(fpath),
                                 'sections': []})
        ch_dir = os.path.join(OUT, 'ch%d' % ch)
        os.makedirs(ch_dir, exist_ok=True)

        for si, s in enumerate(sections):
            s_end = next_leq(s['head_idx'], 1)
            subs = s['subs']
            # 判断是否补虚拟小节（OCR 丢标题）
            virtual_first = None
            if s['num'] == '2.3' and subs and subs[0]['num'] == '2.3.2':
                virtual_first = {'num': '2.3.1', 'title': '2.3.1 导引性传输介质', 'name': '导引性传输介质',
                                 'line': s['line'], 'head_idx': s['head_idx'], 'virtual': True}
            if s['num'] == '2.5' and subs and subs[0]['num'] == '2.5.2':
                virtual_first = {'num': '2.5.1', 'title': '2.5.1 收发器', 'name': '收发器',
                                 'line': s['line'], 'head_idx': s['head_idx'], 'virtual': True}
            all_subs = ([virtual_first] if virtual_first else []) + subs

            kp_specs = []
            if not all_subs:
                # 整节作为一个 KP
                kp_specs.append({'num': s['num'], 'title': s['title'], 'name': s['name'],
                                 'start': s['line'] + 1, 'end': s_end, 'virtual': False})
            else:
                for j, sub in enumerate(all_subs):
                    if sub.get('virtual'):
                        end = subs[0]['line']
                        kp_specs.append({'num': sub['num'], 'title': sub['title'], 'name': sub['name'],
                                         'start': s['line'] + 1, 'end': end, 'virtual': True})
                    else:
                        end = next_leq(sub['head_idx'], 2)
                        kp_specs.append({'num': sub['num'], 'title': sub['title'], 'name': sub['name'],
                                         'start': sub['line'] + 1, 'end': end, 'virtual': False})

            # 真正属于节导语的内容（排除被虚拟小节吃掉的部分）
            first_sub_line = subs[0]['line'] if subs else s_end
            preamble_end = first_sub_line
            if virtual_first:
                # 虚拟小节吃掉了导语 → 节导语为空
                preamble_text = ''
            else:
                preamble_text = clean_md('\n'.join(lines[s['line'] + 1:preamble_end])).strip()
            sec_meta = {
                'id': s['num'], 'title': s['title'], 'name': s['name'], 'chapter': ch,
                'start_line': s['line'] + 1, 'end_line': s_end,
                'preamble': preamble_text, 'kps': [k['num'] for k in kp_specs]
            }
            meta['sections'].append(sec_meta)
            meta['chapters'][-1]['sections'].append({'id': s['num'], 'title': s['title'], 'name': s['name']})

            for kp in kp_specs:
                body_raw = '\n'.join(lines[kp['start']:kp['end']])
                # 先从原始文本收集并拷贝图片
                imgs = []
                def _pre(m):
                    fname = m.group(2)
                    if fname not in imgs: imgs.append(fname)
                    src = os.path.join(IMG_SRC, fname)
                    dst = os.path.join(ASSETS, fname)
                    if os.path.exists(src):
                        if fname not in copied:
                            shutil.copy2(src, dst)
                            copied[fname] = os.path.getsize(dst)
                    else:
                        missing.add(fname)
                    return m.group(0)
                IMG_RE.sub(_pre, body_raw)
                body = clean_md(body_raw).strip()
                # 去掉可能出现的重复标题行
                body_lines = body.splitlines()
                while body_lines and not body_lines[0].strip():
                    body_lines.pop(0)
                if body_lines and HEAD_RE.match(body_lines[0]) and clean_title(HEAD_RE.match(body_lines[0]).group(2)) in (kp['title'], kp['name']):
                    body_lines.pop(0)
                body = '\n'.join(body_lines).strip()
                fm = [
                    '---',
                    'id: "%s"' % kp['num'],
                    'title: "%s"' % kp['title'].replace('"', '\\"'),
                    'chapter: %d' % ch,
                    'chapter_title: "%s"' % ch_title,
                    'section: "%s"' % s['num'],
                    'section_title: "%s"' % s['title'].replace('"', '\\"'),
                    'importance: 0',
                    'tags: []',
                    'aliases: []',
                    'links: []',
                    'source_lines: [%d, %d]' % (kp['start'], kp['end']),
                    '---',
                    '',
                    '# %s' % kp['title'],
                    '',
                    '## 教材原文',
                    '',
                    body,
                    ''
                ]
                md_path = os.path.join(ch_dir, kp['num'] + '.md')
                io.open(md_path, 'w', encoding='utf-8', newline='\n').write('\n'.join(fm))
                rec = {
                    'id': kp['num'], 'title': kp['title'], 'name': kp['name'], 'chapter': ch,
                    'section': s['num'], 'section_title': s['title'], 'file': os.path.relpath(md_path, KB),
                    'chars': len(body), 'imgs': imgs, 'virtual_heading': kp['virtual'],
                    'source_lines': [kp['start'], kp['end']]
                }
                meta['kps'].append(rec)
                catalog_lines.append('- %s | 第%d章 %s | %s | %s | %d 字' % (
                    kp['num'], ch, CHAPTERS[ch], s['num'], kp['title'], len(body)))
        print('CH%d KPs=%d' % (ch, len([k for k in meta['kps'] if k['chapter'] == ch])))

    json.dump(meta, io.open(os.path.join(OUT, '_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    io.open(os.path.join(OUT, 'catalog.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(catalog_lines) + '\n')
    print('total KPs', len(meta['kps']), 'sections', len(meta['sections']))
    print('images copied', len(copied), 'bytes', sum(copied.values()), 'missing', len(missing), list(missing)[:5])
    print('avg chars', round(sum(k['chars'] for k in meta['kps']) / len(meta['kps'])))
    # 报告超大/过小 KP
    for k in sorted(meta['kps'], key=lambda x: -x['chars'])[:8]:
        print('  big', k['id'], k['chars'], k['title'])
    print('  small:', [(k['id'], k['chars']) for k in meta['kps'] if k['chars'] < 250])

if __name__ == '__main__':
    main()
