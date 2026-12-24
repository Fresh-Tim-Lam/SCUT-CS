import re, html
from pathlib import Path

p = Path(r"D:\AAA_Courses\实验对比\_lesson_page_files\1827235921620730624.html")
s = p.read_text(encoding="utf-8", errors="ignore")
m = re.search(r"<audio[^>]*>", s)
tag = html.unescape(m.group(0))
src = re.search(r'src="([^"]+)"', tag).group(1)
live = re.search(r'data-liveid="(\d+)"', tag)
print("src_len", len(src))
print("liveid", live.group(1) if live else None)
Path(r"D:\AAA_Courses\实验对比\_audio_url.txt").write_text(src, encoding="utf-8")
print(src[:300])
