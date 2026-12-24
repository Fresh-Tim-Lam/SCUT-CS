from pathlib import Path
import json
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
TARGETS = [
    (r"第1章_绪论_1&2", "P001.jpg"),
    (r"第2章_物理层_2_续", "P001.jpg"),
    (r"第四章_MAC2剩_第五章Part1", "P001.jpg"),
    (r"第五章_网络层_Part2_路由选择_2", "P001.jpg"),
    (r"第六章_传输层_2", "P001.jpg"),
    (r"第五章_网络层_Part3_其他", "P001.jpg"),
]
eng = RapidOCR()
for folder, fn in TARGETS:
    p = ROOT / folder / fn
    r, _ = eng(str(p))
    print(f"=== {folder}/{fn} ===")
    items = []
    for box, text, score in (r or []):
        xs = [pt[0] for pt in box]
        ys = [pt[1] for pt in box]
        items.append((round(min(ys), 1), round(min(xs), 1), text))
    for y, x, t in sorted(items):
        print(f"  y={y:6.1f} x={x:6.1f}  {t}")
