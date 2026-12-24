from pathlib import Path
import json, time
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
OUT = Path(r"D:\AAA_Courses\实验对比\ykt_ocr_probe2.json")

targets = [
    "实验2_报文抓取和协议分析",
    "实验相关_路由器的基本操作",
    "第3章_数据链路层_1",
    "第六章_传输层_3",
]

eng = RapidOCR()
res = {}
done = 0
for name in targets:
    d = ROOT / name
    files = sorted(d.glob("P*.jpg"))[2:10]  # P003..P010
    for f in files:
        done += 1
        r, _ = eng(str(f))
        lines = [x[1] for x in (r or [])]
        res[str(f)] = lines
        print(f"{done} {name} {f.name} lines={len(lines)} :: {' | '.join(lines[:6])[:120]}", flush=True)

OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("done", done)
