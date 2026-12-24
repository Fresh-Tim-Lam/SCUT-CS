"""把复习课程.md 渲染成自包含的单页 HTML 前端"""
import re
import html
from pathlib import Path

BASE = Path(r"D:\AAA_Courses\现代操作系统\os_review_materials")
MD_PATH = BASE / "复习课程.md"
OUT_PATH = BASE / "index.html"
IMG_DIR = BASE / "关键图解"

# ============ 极简 Markdown → HTML 渲染 ============

def inline_md(text: str) -> str:
    """处理行内 Markdown：**bold** `code`"""
    # **bold**
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    # `code`
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    # [text](url)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" target="_blank">\1</a>', text)
    return text

def convert_table(lines):
    """把 markdown table 转成 HTML table"""
    rows = []
    for ln in lines:
        ln = ln.strip()
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.split("|")[1:-1]]
            rows.append(cells)
    if not rows:
        return ""
    # 跳过分隔行（---|---）
    rows = [r for r in rows if not all(set(c) <= {"-", ":", " "} for c in r)]
    if len(rows) < 2:
        return ""
    header = rows[0]
    body = rows[1:]
    out = ['<table class="md-table"><thead><tr>']
    for h in header:
        out.append(f"<th>{inline_md(h)}</th>")
    out.append("</tr></thead><tbody>")
    for r in body:
        out.append("<tr>")
        for c in r:
            out.append(f"<td>{inline_md(c)}</td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    return "\n".join(out)

def render_markdown(md: str) -> str:
    lines = md.split("\n")
    out = []
    i = 0
    in_code = False
    code_buf = []
    in_list = False
    list_items = []
    blockquote = []
    chapter_titles = []

    while i < len(lines):
        ln = lines[i]

        # --- 代码块 ---
        if ln.startswith("```"):
            if in_code:
                out.append(f'<pre class="code-block"><code>{html.escape(chr(10).join(code_buf))}</code></pre>')
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(ln)
            i += 1
            continue

        # --- 表格 ---
        if ln.strip().startswith("|") and i + 1 < len(lines) and lines[i+1].strip().startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            out.append(convert_table(table_lines))
            continue

        # --- 分割线 ---
        if ln.strip() == "---":
            out.append("<hr>")
            i += 1
            continue

        # --- 标题 ---
        h = re.match(r'^(#{1,6})\s+(.+)$', ln)
        if h:
            level = len(h.group(1))
            text = inline_md(h.group(2).strip())
            if level == 2:
                # 提取章号作为锚点
                num_m = re.search(r'第\s*(\d+)\s*章', h.group(2))
                anchor = f"ch-{num_m.group(1)}" if num_m else f"sec-{len(chapter_titles)}"
                chapter_titles.append((anchor, h.group(2)))
                out.append(f'<h{level} id="{anchor}" class="chapter-title" data-chapter="{num_m.group(1) if num_m else ""}">{text}</h{level}>')
            elif level == 3:
                out.append(f'<h{level}>{text}</h{level}>')
            elif level == 4:
                out.append(f'<h{level}>{text}</h{level}>')
            else:
                out.append(f'<h{level}>{text}</h{level}>')
            i += 1
            continue

        # --- 引用块 ---
        if ln.startswith("> "):
            quote_lines = []
            while i < len(lines) and lines[i].startswith(">"):
                quote_lines.append(lines[i].lstrip("> ").strip())
                i += 1
            out.append(f'<blockquote>{inline_md(" ".join(quote_lines))}</blockquote>')
            continue

        # --- 有序列表 ---
        ol = re.match(r'^(\d+)\.\s+(.+)$', ln)
        if ol:
            li_items = []
            while i < len(lines):
                m = re.match(r'^(\d+)\.\s+(.+)$', lines[i])
                if m:
                    li_items.append(inline_md(m.group(2)))
                    i += 1
                elif lines[i].strip() == "":
                    break
                else:
                    break
            out.append("<ol>")
            for li in li_items:
                out.append(f"<li>{li}</li>")
            out.append("</ol>")
            continue

        # --- 无序列表 ---
        ul = re.match(r'^[-*]\s+(.+)$', ln)
        if ul:
            li_items = []
            while i < len(lines):
                m = re.match(r'^[-*]\s+(.+)$', lines[i])
                if m:
                    li_items.append(inline_md(m.group(1)))
                    i += 1
                elif lines[i].strip() == "":
                    break
                else:
                    break
            out.append("<ul>")
            for li in li_items:
                out.append(f"<li>{li}</li>")
            out.append("</ul>")
            continue

        # --- 空行 ---
        if ln.strip() == "":
            i += 1
            continue

        # --- 普通段落 ---
        # 累积连续非空行作为一个段落
        para = [ln]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith("#") and not lines[i].startswith(">") and not lines[i].startswith("|") and not lines[i].startswith("---") and not lines[i].startswith("```") and not re.match(r'^\d+\.\s+', lines[i]) and not re.match(r'^[-*]\s+', lines[i]):
            para.append(lines[i])
            i += 1
        para_text = " ".join(p.strip() for p in para)
        out.append(f"<p>{inline_md(para_text)}</p>")

    return "\n".join(out), chapter_titles

# ============ HTML 模板 ============

HTML_TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>操作系统复习课程 · 杨灿 2026 秋</title>
<style>
/* ========== 主题变量 ========== */
:root {{
  --bg: #fafbfc; --bg-card: #ffffff; --bg-sidebar: #f6f8fa;
  --text: #1f2328; --text-muted: #656d76; --text-subtle: #8b949e;
  --border: #d1d9e0; --border-soft: #e1e8ef;
  --accent: #0969da; --accent-bg: #ddf4ff; --accent-soft: #0969da22;
  --success: #1a7f37; --warn: #9a6700; --danger: #cf222e;
  --shadow: 0 1px 2px rgba(0,0,0,.04), 0 2px 8px rgba(0,0,0,.06);
  --radius: 8px;
  --sidebar-w: 260px; --toc-w: 220px;
}}
[data-theme="dark"] {{
  --bg: #0d1117; --bg-card: #161b22; --bg-sidebar: #0d1117;
  --text: #e6edf3; --text-muted: #9198a1; --text-subtle: #6e7681;
  --border: #30363d; --border-soft: #21262d;
  --accent: #58a6ff; --accent-bg: #1f6feb22; --accent-soft: #58a6ff22;
  --success: #3fb950; --warn: #d29922; --danger: #f85149;
  --shadow: 0 1px 2px rgba(0,0,0,.3), 0 2px 8px rgba(0,0,0,.4);
}}

/* ========== 基础布局 ========== */
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; background: var(--bg); color: var(--text); }}
body {{ font-family: -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", Roboto, sans-serif; font-size: 15px; line-height: 1.7; }}
a {{ color: var(--accent); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}

.layout {{ display: grid; grid-template-columns: var(--sidebar-w) 1fr var(--toc-w); min-height: 100vh; }}

/* ========== 侧栏 ========== */
.sidebar {{
  background: var(--bg-sidebar); border-right: 1px solid var(--border);
  position: sticky; top: 0; height: 100vh; overflow-y: auto;
  padding: 20px 0;
}}
.sidebar-header {{ padding: 0 20px 16px; border-bottom: 1px solid var(--border-soft); margin-bottom: 16px; }}
.sidebar-header h1 {{ font-size: 15px; margin: 0 0 4px; color: var(--text); }}
.sidebar-header .sub {{ font-size: 12px; color: var(--text-muted); }}

.chapter-list {{ list-style: none; padding: 0; margin: 0; }}
.chapter-list li {{ margin: 0; }}
.chapter-list a {{
  display: block; padding: 8px 20px; color: var(--text-muted);
  font-size: 13.5px; border-left: 3px solid transparent;
  transition: all .15s; cursor: pointer;
}}
.chapter-list a:hover {{ background: var(--accent-bg); color: var(--text); }}
.chapter-list a.active {{
  background: var(--accent-bg); color: var(--accent); font-weight: 600;
  border-left-color: var(--accent);
}}
.chapter-list .ch-num {{
  display: inline-block; width: 22px; height: 22px; line-height: 22px;
  text-align: center; border-radius: 50%; font-size: 11px;
  background: var(--border-soft); color: var(--text-muted); margin-right: 8px;
}}
.chapter-list a.active .ch-num {{ background: var(--accent); color: #fff; }}
.chapter-list a.warn .ch-num {{ background: var(--warn); color: #fff; }}
.chapter-list a.danger .ch-num {{ background: var(--danger); color: #fff; }}

/* ========== 主内容 ========== */
.main {{ max-width: 880px; padding: 40px 48px; margin: 0 auto; }}

.content h1 {{ font-size: 26px; margin: 0 0 12px; }}
.content h2 {{
  font-size: 21px; margin: 36px 0 16px; padding-bottom: 8px;
  border-bottom: 1px solid var(--border-soft); scroll-margin-top: 20px;
}}
.content h3 {{ font-size: 17px; margin: 24px 0 10px; color: var(--text); }}
.content h4 {{ font-size: 15px; margin: 18px 0 8px; color: var(--text-muted); }}
.content p {{ margin: 8px 0; }}
.content ul, .content ol {{ margin: 8px 0; padding-left: 24px; }}
.content li {{ margin: 4px 0; }}
.content blockquote {{
  border-left: 3px solid var(--accent); background: var(--accent-bg);
  padding: 10px 16px; margin: 12px 0; border-radius: 0 var(--radius) var(--radius) 0;
  color: var(--text-muted); font-size: 14px;
}}
.content code {{
  background: var(--border-soft); padding: 1px 6px; border-radius: 4px;
  font-family: "JetBrains Mono", Consolas, monospace; font-size: 13px;
}}
.content pre.code-block {{
  background: #1e2530; color: #d4d4d4; padding: 16px 20px;
  border-radius: var(--radius); overflow-x: auto; font-size: 13px;
  line-height: 1.5; margin: 12px 0;
}}
.content pre.code-block code {{ background: transparent; padding: 0; color: inherit; }}
.content hr {{ border: none; border-top: 1px solid var(--border-soft); margin: 28px 0; }}

/* ========== 表格 ========== */
.md-table {{
  width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 14px;
  background: var(--bg-card); border-radius: var(--radius); overflow: hidden;
  border: 1px solid var(--border);
}}
.md-table th {{
  background: var(--bg-sidebar); padding: 10px 14px; text-align: left;
  font-weight: 600; border-bottom: 1px solid var(--border);
}}
.md-table td {{ padding: 9px 14px; border-bottom: 1px solid var(--border-soft); }}
.md-table tr:last-child td {{ border-bottom: none; }}
.md-table tr:hover td {{ background: var(--accent-bg); }}

/* ========== 徽章 ========== */
.badge {{
  display: inline-block; padding: 2px 8px; border-radius: 10px;
  font-size: 11px; font-weight: 600; vertical-align: middle;
}}
.badge-red {{ background: #ffebe9; color: var(--danger); }}
.badge-orange {{ background: #fff8c5; color: var(--warn); }}
.badge-green {{ background: #dafbe1; color: var(--success); }}
[data-theme="dark"] .badge-red {{ background: #67060c; color: #ffa198; }}
[data-theme="dark"] .badge-orange {{ background: #3d2e00; color: #e3b341; }}
[data-theme="dark"] .badge-green {{ background: #0d3320; color: #56d364; }}

/* ========== TOC 右侧 ========== */
.toc {{
  position: sticky; top: 0; height: 100vh; overflow-y: auto;
  padding: 40px 20px; border-left: 1px solid var(--border);
}}
.toc h4 {{ font-size: 12px; color: var(--text-subtle); margin: 0 0 12px; text-transform: uppercase; letter-spacing: .5px; }}
.toc ul {{ list-style: none; padding: 0; margin: 0; }}
.toc li {{ margin: 0; }}
.toc a {{
  display: block; padding: 4px 0; font-size: 13px; color: var(--text-muted);
  border-left: 2px solid transparent; padding-left: 10px; margin-left: -10px;
}}
.toc a:hover, .toc a.active {{ color: var(--accent); border-left-color: var(--accent); }}
.toc a.sub {{ font-size: 12px; padding-left: 24px; color: var(--text-subtle); }}

/* ========== 顶栏 ========== */
.topbar {{
  position: fixed; top: 0; right: 0; z-index: 100;
  padding: 12px 20px; display: flex; gap: 10px;
}}
.btn {{
  display: inline-flex; align-items: center; gap: 6px;
  padding: 6px 14px; border-radius: 20px; border: 1px solid var(--border);
  background: var(--bg-card); color: var(--text); cursor: pointer;
  font-size: 13px; transition: all .15s;
}}
.btn:hover {{ border-color: var(--accent); color: var(--accent); }}

/* ========== 进度条 ========== */
.progress-bar {{
  position: fixed; top: 0; left: 0; height: 3px; z-index: 999;
  background: var(--accent); transition: width .15s;
}}

/* ========== 关键图解 ========== */
.fig-grid {{
  display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 12px; margin: 12px 0;
}}
.fig-card {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: var(--radius); overflow: hidden; cursor: pointer;
  transition: transform .15s, box-shadow .15s;
}}
.fig-card:hover {{ transform: translateY(-2px); box-shadow: var(--shadow); }}
.fig-card img {{ width: 100%; display: block; }}
.fig-card .fig-label {{ padding: 6px 10px; font-size: 12px; color: var(--text-muted); }}

/* ========== 章节卡片 ========== */
.chapter-intro {{
  background: linear-gradient(135deg, var(--accent-bg), transparent);
  border: 1px solid var(--border-soft); border-radius: var(--radius);
  padding: 16px 20px; margin: 16px 0 20px;
}}

/* ========== 滚动条美化 ========== */
::-webkit-scrollbar {{ width: 8px; height: 8px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: var(--border); border-radius: 4px; }}
::-webkit-scrollbar-thumb:hover {{ background: var(--text-subtle); }}

/* ========== 响应式 ========== */
@media (max-width: 1100px) {{
  .layout {{ grid-template-columns: var(--sidebar-w) 1fr; }}
  .toc {{ display: none; }}
}}
@media (max-width: 720px) {{
  .layout {{ grid-template-columns: 1fr; }}
  .sidebar {{ position: relative; height: auto; }}
  .main {{ padding: 24px; }}
}}
</style>
</head>
<body>
<div class="progress-bar" id="progress"></div>
<div class="topbar">
  <button class="btn" id="themeBtn" title="切换主题">🌓</button>
  <button class="btn" id="topBtn" title="回到顶部">↑ 顶部</button>
</div>

<div class="layout">
  <!-- 侧栏：章节导航 -->
  <nav class="sidebar">
    <div class="sidebar-header">
      <h1>OS 复习</h1>
      <div class="sub">杨灿 · 2026 秋</div>
    </div>
    <ul class="chapter-list" id="navList">
{sidebar_html}
    </ul>
  </nav>

  <!-- 主内容 -->
  <main class="main content" id="mainContent">
{content_html}
  </main>

  <!-- 右侧 TOC -->
  <aside class="toc" id="toc">
{toc_html}
  </aside>
</div>

<script>
// ============ 主题切换 ============
const themeBtn = document.getElementById('themeBtn');
if (localStorage.getItem('theme') === 'dark') {{
  document.documentElement.setAttribute('data-theme', 'dark');
}}
themeBtn.addEventListener('click', () => {{
  const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
  if (isDark) {{
    document.documentElement.removeAttribute('data-theme');
    localStorage.setItem('theme', 'light');
  }} else {{
    document.documentElement.setAttribute('data-theme', 'dark');
    localStorage.setItem('theme', 'dark');
  }}
}});

// ============ 侧栏导航 ============
document.querySelectorAll('#navList a').forEach(a => {{
  a.addEventListener('click', (e) => {{
    e.preventDefault();
    const id = a.getAttribute('href').slice(1);
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }});
}});

// ============ 滚动进度 + 当前章节高亮 ============
const progress = document.getElementById('progress');
const sections = document.querySelectorAll('.chapter-title');
const navLinks = document.querySelectorAll('#navList a');
const tocLinks = document.querySelectorAll('#toc a');

function onScroll() {{
  const scrollTop = window.scrollY;
  const docH = document.documentElement.scrollHeight - window.innerHeight;
  const pct = Math.min(100, (scrollTop / docH) * 100);
  progress.style.width = pct + '%';

  // 当前章节
  let current = '';
  sections.forEach(s => {{
    if (s.offsetTop - 120 <= scrollTop) current = s.id;
  }});
  navLinks.forEach(a => {{
    a.classList.toggle('active', a.getAttribute('href') === '#' + current);
  }});
  tocLinks.forEach(a => {{
    a.classList.toggle('active', a.getAttribute('href') === '#' + current);
  }});
}}
window.addEventListener('scroll', onScroll, {{ passive: true }});

// ============ 回到顶部 ============
document.getElementById('topBtn').addEventListener('click', () => {{
  window.scrollTo({{ top: 0, behavior: 'smooth' }});
}});

// ============ 图解 lightbox ============
document.querySelectorAll('.fig-card').forEach(card => {{
  card.addEventListener('click', () => {{
    const img = card.querySelector('img');
    const overlay = document.createElement('div');
    overlay.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.85);z-index:9999;display:flex;align-items:center;justify-content:center;cursor:zoom-out;';
    const big = document.createElement('img');
    big.src = img.src;
    big.style.cssText = 'max-width:95vw;max-height:92vh;border-radius:8px;box-shadow:0 8px 32px rgba(0,0,0,.5);';
    overlay.appendChild(big);
    overlay.addEventListener('click', () => overlay.remove());
    document.body.appendChild(overlay);
  }});
}});

// 初始化
onScroll();
</script>
</body>
</html>
"""

# ============ 主流程 ============

# 1. 读 Markdown
md_text = MD_PATH.read_text(encoding="utf-8")

# 2. 渲染 Markdown → HTML + 提取章节
content_html, chapters = render_markdown(md_text)

# 3. 侧栏导航
sidebar_items = []
chapter_meta = {
    "ch-0": {"label": "必考清单", "class": "danger"},
    "ch-1": {"label": "绪论", "class": ""},
    "ch-2": {"label": "进程管理", "class": "warn"},
    "ch-3": {"label": "内存管理", "class": "warn"},
    "ch-4": {"label": "文件管理", "class": ""},
    "ch-5": {"label": "设备管理", "class": ""},
    "ch-6": {"label": "真题演练", "class": "danger"},
}
for anchor, full_title in chapters:
    num_m = re.search(r'第\s*(\d+)\s*章', full_title)
    num = num_m.group(1) if num_m else ""
    label = chapter_meta.get(anchor, {}).get("label", full_title)
    cls = chapter_meta.get(anchor, {}).get("class", "")
    sidebar_items.append(
        f'<li><a href="#{anchor}" class="{cls}">'
        f'<span class="ch-num">{num}</span>{label}</a></li>'
    )
sidebar_html = "\n".join(sidebar_items)

# 4. 右侧 TOC（只列 h2/h3）
toc_lines = []
for anchor, full_title in chapters:
    num_m = re.search(r'第\s*(\d+)\s*章', full_title)
    num = num_m.group(1) if num_m else ""
    clean = re.sub(r'^第\s*\d+\s*章\s*·\s*', '', full_title)
    toc_lines.append(f'<li><a href="#{anchor}">第{num}章 · {clean}</a></li>')
toc_html = f"<h4>目录</h4>\n<ul>\n" + "\n".join(toc_lines) + "\n</ul>"

# 5. 填充模板
final = HTML_TEMPLATE.format(
    sidebar_html=sidebar_html,
    content_html=content_html,
    toc_html=toc_html,
)

# 6. 写文件
OUT_PATH.write_text(final, encoding="utf-8")

print(f"✅ index.html 已生成")
print(f"   路径：{OUT_PATH}")
print(f"   体积：{len(final):,} 字符 / {len(final.encode('utf-8'))/1024:.1f} KB")
print(f"   章节：{len(chapters)} 个")
print()
print("🎉 双击打开即可浏览（自包含，无外部依赖）")
