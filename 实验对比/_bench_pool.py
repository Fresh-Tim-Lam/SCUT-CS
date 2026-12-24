import os, time, sys
from pathlib import Path
from multiprocessing import Pool

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

ROOT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
files = sorted(str(p) for p in ROOT.rglob("P*.jpg"))[100:116]

_eng = None

def _init():
    global _eng
    from rapidocr_onnxruntime import RapidOCR
    _eng = RapidOCR(config_path=r"D:\AAA_Courses\实验对比\rapidocr_cfg_thread1.yaml")

def _work(p):
    r, _ = _eng(p)
    return p, len(r or [])

if __name__ == "__main__":
    t0 = time.time()
    with Pool(8, initializer=_init) as pool:
        out = list(pool.imap_unordered(_work, files, chunksize=1))
    dt = time.time() - t0
    print("n", len(out), "time %.1fs" % dt, "per img %.2fs" % (dt / len(out)))
    print(out[:3])
