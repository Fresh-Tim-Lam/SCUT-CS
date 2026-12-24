from pathlib import Path
import json, time, os, sys
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
OUT = Path(r"D:\AAA_Courses\实验对比\ykt_ocr_probe.json")

N = int(sys.argv[1]) if len(sys.argv) > 1 else 4

eng = RapidOCR()
dirs = sorted([d for d in ROOT.iterdir() if d.is_dir()])
res = {}

t0 = time.time()
done = 0
for d in dirs:
    files = sorted(d.glob("P*.jpg"))[:N]
    for f in files:
        t1 = time.time()
        r, _ = eng(str(f))
        lines = [x[1] for x in (r or [])]
        res[str(f)] = lines
        done += 1
        print(f"{done} {time.time()-t1:.1f}s {f.parent.name[:18]} {f.name}  lines={len(lines)}", flush=True)

OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("done", done, f"{time.time()-t0:.0f}s", flush=True)
