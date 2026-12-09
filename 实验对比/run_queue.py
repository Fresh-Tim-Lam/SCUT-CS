# -*- coding: utf-8 -*-
"""队列监督：等现代操作系统(run_os_all)结束后，接着跑软件工程概论(run_seg_all)。"""
import os
import subprocess
import sys
import time

OS_LOG = r"D:\AAA_Courses\实验对比\操作系统_hybrid_full\run_small.log"
OS_DONE_DIR = r"D:\AAA_Courses\实验对比\操作系统_hybrid_full\seg_15b"
SE_SCRIPT = r"D:\AAA_Courses\实验对比\run_seg_all.py"
SE_LOG = r"D:\AAA_Courses\实验对比\软工_hybrid_full\run.log"


def tail_lines(path, n=40):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().splitlines()[-n:]
    except Exception:
        return []


def wait_os_finished():
    print("[queue] 等待现代操作系统结束 ...", flush=True)
    last = None
    stalled = 0
    while True:
        lines = tail_lines(OS_LOG)
        cur = lines[-1] if lines else ""
        # 结束信号：出现 seg_15b 的 done/FAILED 行；或日志 8 分钟无更新（进程退出/卡死）
        if cur and "seg_15b" in cur and ("done in" in cur or "FAILED" in cur):
            print("[queue] 现代操作系统已到末段并收尾", flush=True)
            break
        if os.path.exists(os.path.join(OS_DONE_DIR, ".done")):
            print("[queue] seg_15b 已 done", flush=True)
            break
        if cur == last and cur:
            stalled += 1
        else:
            stalled = 0
        last = cur
        if stalled >= 8:  # 约 8 分钟无新日志 -> 视为 run_os_all 已退出
            print("[queue] 现代操作系统日志停滞，开始软工", flush=True)
            break
        time.sleep(60)
    time.sleep(60)
    print("[queue] 开始软件工程概论", flush=True)


if __name__ == "__main__":
    os.makedirs(os.path.dirname(SE_LOG), exist_ok=True)
    wait_os_finished()
    r = subprocess.run([sys.executable, SE_SCRIPT])
    print(f"[queue] 软件工程概论结束 code={r.returncode}", flush=True)
