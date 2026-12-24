import os, time, json
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

from pathlib import Path
from multiprocessing import Pool

ROOT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
OUT = Path(r"D:\AAA_Courses\实验对比\ykt_ocr_all.json")

_eng = None


def _init():
    global _eng
    from rapidocr_onnxruntime import RapidOCR
    _eng = RapidOCR(config_path=r"D:\AAA_Courses\实验对比\rapidocr_cfg_thread1.yaml")


def _work(path_str):
    import numpy as np
    from PIL import Image
    im = Image.open(path_str).convert("RGB")
    w = 960
    h = int(im.height * w / im.width)
    im = im.resize((w, h))
    r, _ = _eng(np.array(im))
    lines = []
    for box, text, score in (r or []):
        xs = [pt[0] for pt in box]
        ys = [pt[1] for pt in box]
        lines.append([round(min(xs), 1), round(min(ys), 1), text])
    return path_str, lines


def main():
    files = sorted(str(p) for p in ROOT.rglob("P*.jpg"))
    result = {}
    if OUT.exists():
        try:
            result = json.loads(OUT.read_text(encoding="utf-8"))
        except Exception:
            result = {}
    todo = [f for f in files if f not in result]
    print(f"total {len(files)} done {len(result)} todo {len(todo)}", flush=True)
    t0 = time.time()
    with Pool(processes=24, initializer=_init) as pool:
        for idx, (p, lines) in enumerate(pool.imap_unordered(_work, todo, chunksize=1), 1):
            result[p] = lines
            if idx % 30 == 0 or idx == len(todo):
                print(f"{len(result)}/{len(files)} +{idx} {time.time()-t0:.0f}s", flush=True)
                OUT.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    print("done", len(result), f"{time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
