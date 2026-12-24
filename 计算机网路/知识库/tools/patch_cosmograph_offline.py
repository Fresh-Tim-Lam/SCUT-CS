# -*- coding: utf-8 -*-
"""把 Cosmograph 打包后的 DuckDB-WASM CDN 地址改为本地 vendor/duckdb/ 地址（离线可用）。
   每次修改 frontend/vendor-entry.js 并重新 esbuild 打包后执行本脚本。"""
import io, re, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
KB = r'D:\AAA_Courses\计算机网路\知识库'
FRONT = os.path.join(KB, 'frontend')
BUNDLE = os.path.join(KB, 'galaxy', 'vendor', 'cosmograph.bundle.js')
DUCK_SRC = os.path.join(FRONT, 'node_modules', '@duckdb', 'duckdb-wasm', 'dist')
DUCK_DST = os.path.join(KB, 'galaxy', 'vendor', 'duckdb')

def main():
    os.makedirs(DUCK_DST, exist_ok=True)
    for fn in ['duckdb-mvp.wasm', 'duckdb-browser-mvp.worker.js']:
        s = os.path.join(DUCK_SRC, fn)
        d = os.path.join(DUCK_DST, fn)
        if not os.path.exists(d) or os.path.getsize(d) != os.path.getsize(s):
            shutil.copy2(s, d)
            print('copied', fn, os.path.getsize(d))
    s = io.open(BUNDLE, encoding='utf-8').read()
    # 定位 FD() 函数：function FD(){let t="https://cdn.jsdelivr.net/npm/".concat(...);return{...}}
    m = re.search(r'function (FD|[\w$]+)\(\)\{let t="https://cdn\.jsdelivr\.net/npm/"', s)
    if not m:
        if 'vendor/duckdb' in s:
            print('already patched')
            return
        raise SystemExit('cannot locate DuckDB bundle function in bundle')
    name = m.group(1)
    start = m.start()
    # 用括号配对找到函数结尾
    i = s.index('{', start)
    depth = 0
    end = None
    for j in range(i, len(s)):
        ch = s[j]
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                end = j + 1
                break
    old = s[start:end]
    new = ('function %s(){let t=new URL("vendor/duckdb/",document.baseURI).href;'
           'return{mvp:{mainModule:t+"duckdb-mvp.wasm",mainWorker:t+"duckdb-browser-mvp.worker.js"},'
           'eh:{mainModule:t+"duckdb-mvp.wasm",mainWorker:t+"duckdb-browser-mvp.worker.js"}}}') % name
    s = s[:start] + new + s[end:]
    io.open(BUNDLE, 'w', encoding='utf-8').write(s)
    print('patched DuckDB bundle function:', len(old), '->', len(new))
    # 确认不再引用 jsdelivr 的 duckdb 地址
    print('remaining duckdb jsdelivr refs:', s.count('cdn.jsdelivr.net/npm/') - s.count('spectorjs'))

if __name__ == '__main__':
    main()
