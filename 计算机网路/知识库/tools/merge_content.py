# -*- coding: utf-8 -*-
"""合并 content/ch*.json 精讲 → 写回 source_kps/chN/*.md（frontmatter + 教材原文 + 结构化精讲）并生成 _index.json"""
import io, os, json, re, sys, glob

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
KB = r'D:\AAA_Courses\计算机网路\知识库'
SRC = os.path.join(KB, 'source_kps')
CONTENT = os.path.join(KB, 'content')

CN_FILES = ['ch1.json', 'ch2.json', 'ch3.json', 'ch4.json', 'ch5a.json', 'ch5b.json',
            'ch6.json', 'ch7.json', 'ch8.json', 'ch9a.json', 'ch9b.json']

def q(s):
    return json.dumps(str(s), ensure_ascii=False)

def main():
    meta = json.load(io.open(os.path.join(SRC, '_meta.json'), encoding='utf-8'))
    kp_ids = [k['id'] for k in meta['kps']]
    id_set = set(kp_ids)
    parts = {}
    analyses = {}
    for fn in CN_FILES:
        d = json.load(io.open(os.path.join(CONTENT, fn), encoding='utf-8'))
        ch = d.get('chapter')
        analyses[fn] = d.get('analysis', {})
        for k, v in d['kps'].items():
            if k in parts:
                raise SystemExit('duplicate kp in content: ' + k)
            parts[k] = v
    missing = [k for k in kp_ids if k not in parts]
    extra = [k for k in parts if k not in id_set]
    if missing or extra:
        raise SystemExit('missing=%s extra=%s' % (missing, extra))

    errs = []
    for k in kp_ids:
        v = parts[k]
        for field in ('importance', 'tags', 'aliases', 'exam', 'links', 'summary', 'jijiang'):
            if field not in v:
                errs.append((k, 'missing ' + field))
        if not (1 <= int(v.get('importance', 0)) <= 3):
            errs.append((k, 'importance'))
        for l in v.get('links', []):
            if l not in id_set: errs.append((k, 'bad link ' + l))
            if l == k: errs.append((k, 'self link'))
        if '\n## ' in '\n' + v.get('jijiang', '') or re.search(r'^##\s', v.get('jijiang', ''), re.M):
            errs.append((k, 'h2 in jijiang'))
        if len(v.get('summary', '')) < 100:
            errs.append((k, 'summary short'))
        if 'jijiang' in v and len(v['jijiang']) < 500:
            errs.append((k, 'jijiang short'))
        if not re.match(r'^>\s*\*\*这个知识点是什么[：:]', v.get('jijiang', '').lstrip()):
            errs.append((k, 'no lead'))
    if errs:
        print('ERRORS', len(errs))
        for e in errs[:40]: print(' ', e)
        raise SystemExit(1)
    print('content validation OK, 148 KPs')

    # 写回 md
    index_kps = []
    for k in meta['kps']:
        kp = k['id']
        v = parts[kp]
        path = os.path.join(KB, k['file'])
        raw = io.open(path, encoding='utf-8').read()
        # 提取教材原文块（## 教材原文 之后到文件尾或下一个 ##）
        m = re.search(r'^## 教材原文\s*$', raw, re.M)
        if not m:
            raise SystemExit('no 教材原文 in ' + path)
        body = raw[m.end():].strip()
        # 如果之前已合并过，截断旧的结构化精讲
        cut = body.find('\n## 结构化精讲')
        if cut != -1:
            body = body[:cut].strip()
        fm = [
            '---',
            'id: %s' % q(kp),
            'title: %s' % q(k['title']),
            'chapter: %d' % k['chapter'],
            'chapter_title: %s' % q(meta['chapters'][k['chapter'] - 1]['title']),
            'section: %s' % q(k['section']),
            'section_title: %s' % q(k['section_title']),
            'importance: %d' % int(v['importance']),
            'tags: %s' % json.dumps(v['tags'], ensure_ascii=False),
            'aliases: %s' % json.dumps(v['aliases'], ensure_ascii=False),
            'links: %s' % json.dumps(v['links'], ensure_ascii=False),
            'exam: %s' % q(v['exam']),
            'summary: %s' % q(v['summary']),
            'source_lines: [%d, %d]' % (k['source_lines'][0], k['source_lines'][1]),
            '---',
            '',
            '# %s' % k['title'],
            '',
            '## 教材原文',
            '',
            body,
            '',
            '## 结构化精讲',
            '',
            v['jijiang'].strip(),
            ''
        ]
        io.open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(fm))
        index_kps.append({
            'id': kp, 'title': k['title'], 'name': k['name'], 'chapter': k['chapter'],
            'section': k['section'], 'section_title': k['section_title'],
            'importance': int(v['importance']), 'tags': v['tags'], 'aliases': v['aliases'],
            'exam': v['exam'], 'links': v['links'], 'summary': v['summary'],
            'file': k['file'].replace('\\', '/'),
            'yuanwen_chars': len(body), 'jijiang_chars': len(v['jijiang']),
            'imgs': k['imgs']
        })
    # 重新构建 overview + index
    overview = {
        'chapters': meta['chapters'],
        'sections': meta['sections'],
        'kps': index_kps,
        'stats': {
            'kps': len(index_kps),
            'chapters': len(meta['chapters']),
            'sections': len(meta['sections']),
            'yuanwen_chars': sum(k['chars'] for k in meta['kps']),
            'jijiang_chars': sum(len(parts[k]['jijiang']) for k in kp_ids),
        }
    }
    json.dump(overview, io.open(os.path.join(SRC, '_index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(analyses, io.open(os.path.join(SRC, '_analysis.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('merged all md; stats:', overview['stats'])

if __name__ == '__main__':
    main()
