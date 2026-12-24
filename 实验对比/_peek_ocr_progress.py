import json, sys, time
from pathlib import Path

p = Path(r"D:\AAA_Courses\实验对比\ykt_ocr_all.json")
if p.exists():
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        print("saved images:", len(d))
    except Exception as e:
        print("json busy/incomplete")
else:
    print("no file yet")
