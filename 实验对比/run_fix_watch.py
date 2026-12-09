# -*- coding: utf-8 -*-
"""补齐监督任务：
1. 轮询等待主进程(run_book_segments, pid 35352)退出且 seg_12/seg_13 有结论
2. GPU 空闲缓冲后，把 seg_10(400-439) 拆成 seg_10a(400-419)/seg_10b(420-439) 补齐
3. 输出最终各段状态
"""
import os
import subprocess
import sys
import time

os.environ["PYTHONPATH"] = r"D:\AAA_Courses\mineru_deps" + os.pathsep + os.environ.get("PYTHONPATH", "")
sys.path.insert(0, r"D:\AAA_Courses\mineru_deps")
os.environ.setdefault("MINERU_PROCESSING_WINDOW_SIZE", "2")
os.environ.setdefault("MINERU_TOOLS_CONFIG_JSON", r"D:\AAA_Courses\models_cache\mineru.json")
os.environ.setdefault("MODELSCOPE_CACHE", r"D:\AAA_Courses\models_cache")

from mineru.cli.client import main

PDF = r"D:\AAA_Courses\数字通信原理\数字通信原理.pdf"
OUT_BASE = r"D:\AAA_Courses\实验对比\数通_hybrid_full"
MAIN_PID = 35352
FIX_SEGS = [  # (输出段名, start, end)
    ("seg_10a", 400, 419),
    ("seg_10b", 420, 439),
]


def log(msg):
    line = time.strftime("[%H:%M:%S] ") + msg
    print(line, flush=True)
    with open(os.path.join(OUT_BASE, "run_fix.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def pid_alive(pid):
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"],
                             capture_output=True, text=True, timeout=30).stdout
        return str(pid) in out
    except Exception:
        return False


def seg_state(name):
    out = os.path.join(OUT_BASE, name)
    if os.path.exists(os.path.join(out, ".done")):
        return "done"
    if os.path.isdir(out):
        return "partial"
    return "missing"


def wait_main_exit():
    log(f"等待主进程(pid={MAIN_PID})与 seg_12/seg_13 结束 ...")
    while True:
        s12, s13 = seg_state("seg_12"), seg_state("seg_13")
        alive = pid_alive(MAIN_PID)
        log(f"  主进程存活={alive}  seg_12={s12} seg_13={s13}")
        if not alive and s12 in ("done",) and s13 in ("done",):
            log("主任务全部结束，缓冲 120s 释放 GPU ...")
            time.sleep(120)
            return
        if not alive and s12 != "done" and s13 != "done" and s12 == "missing" and s13 == "missing":
            # 主进程已退出但段缺失（异常），直接进入补齐
            time.sleep(30)
            return
        time.sleep(60)


def run_seg(name, s, e):
    out = os.path.join(OUT_BASE, name)
    if os.path.exists(os.path.join(out, ".done")):
        log(f"{name}: skip (done)")
        return True
    t0 = time.time()
    log(f"{name}: pages {s}-{e} start")
    try:
        main.main(args=["-p", PDF, "-o", out, "-b", "hybrid-engine", "--effort", "high",
                        "-s", str(s), "-e", str(e)], standalone_mode=False)
    except Exception as exc:
        log(f"{name}: FAILED {exc!r}")
        return False
    open(os.path.join(out, ".done"), "w").write("ok")
    log(f"{name}: done in {(time.time()-t0)/60:.1f} min")
    return True


if __name__ == "__main__":
    wait_main_exit()
    ok = True
    for name, s, e in FIX_SEGS:
        if seg_state(name) == "done":
            log(f"{name}: skip (done)")
            continue
        ok = run_seg(name, s, e) and ok
    # 最终状态汇总
    log("--- 最终段状态 ---")
    order = [f"seg_{i:02d}" for i in range(10)] + ["seg_10a", "seg_10b"] + [f"seg_{i:02d}" for i in range(11, 14)]
    for name in order:
        log(f"  {name}: {seg_state(name)}")
    log("补齐任务结束")
