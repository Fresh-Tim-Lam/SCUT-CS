from pathlib import Path
import json
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
OUT = Path(r"D:\AAA_Courses\实验对比\ykt_ocr_warmups.json")

TARGETS = [
    (r"第1章_绪论_1&2", "P001.jpg"),
    (r"第1章_绪论_2", "P001.jpg"),
    (r"第1章_绪论_2", "P002.jpg"),
    (r"第2章_物理层_2", "P001.jpg"),
    (r"第2章_物理层_2_续", "P001.jpg"),
    (r"第3章_数据链路层_1", "P003.jpg"),
    (r"第3章_数据链路层_2", "P001.jpg"),
    (r"第四章_MAC2剩_第五章Part1", "P001.jpg"),
    (r"第四章_介质访问控制子层_1", "P002.jpg"),
    (r"第四章_介质访问控制子层_1&2", "P001.jpg"),
    (r"第五章_Part1_IPv4协议_续", "P001.jpg"),
    (r"第五章_Part1_IPv4续_IPv6", "P001.jpg"),
    (r"第五章_网络层_Part2_路由选择_1", "P001.jpg"),
    (r"第五章_网络层_Part2_路由选择_2", "P001.jpg"),
    (r"第五章_网络层_Part3_其他", "P001.jpg"),
    (r"第六章_传输层_1", "P002.jpg"),
    (r"第六章_传输层_2", "P001.jpg"),
    (r"第七章_应用层_2", "P001.jpg"),
]

eng = RapidOCR()
out = {}
for folder, fn in TARGETS:
    p = ROOT / folder / fn
    r, _ = eng(str(p))
    items = []
    for box, text, score in (r or []):
        xs = [pt[0] for pt in box]
        ys = [pt[1] for pt in box]
        items.append({
            "x": round(min(xs), 1), "y": round(min(ys), 1),
            "cx": round(sum(xs) / 4, 1), "cy": round(sum(ys) / 4, 1),
            "text": text, "score": round(score, 2),
        })
    # 按行聚类（cy 差 < 18px 算同一行）再按 x 排序
    items.sort(key=lambda it: (it["cy"], it["cx"]))
    rows = []
    for it in items:
        if rows and abs(it["cy"] - rows[-1]["cy0"]) < 18:
            rows[-1]["items"].append(it)
        else:
            rows.append({"cy0": it["cy"], "items": [it]})
    for row in rows:
        row["items"].sort(key=lambda it: it["cx"])
        row["text"] = " | ".join(x["text"] for x in row["items"])
    ordered = [{"y": round(row["cy0"], 1), "text": row["text"]} for row in rows]
    key = f"{folder}/{fn}"
    out[key] = ordered
    print(f"=== {key} ===")
    for row in ordered:
        print(f"  y={row['y']:6.1f}  {row['text']}")

OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("saved", OUT)
