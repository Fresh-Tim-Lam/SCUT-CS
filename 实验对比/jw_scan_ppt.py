"""快速判断每节课里 PPT 多还是桌面多"""
import os
from PIL import Image
import numpy as np

root = r"D:\AAA_Courses\现代操作系统\operating_sys_ppt_downloaded"
for d in sorted(os.listdir(root)):
    dp = os.path.join(root, d)
    if not os.path.isdir(dp):
        continue
    files = sorted([f for f in os.listdir(dp) if f.endswith(".jpg")])
    if not files:
        continue

    ppt_like = 0
    sample_count = 0
    # 抽样 5 个位置
    positions = [0, len(files) // 4, len(files) // 2, 3 * len(files) // 4, len(files) - 1]
    for i in positions:
        fp = os.path.join(dp, files[i])
        try:
            img = Image.open(fp).convert("L")
            arr = np.array(img)
            mean = arr.mean()
            std = arr.std()
            # PPT：浅色底 mean>140 + 有对比度 std>30
            if mean > 140 and std > 30:
                ppt_like += 1
            sample_count += 1
        except Exception:
            pass

    if ppt_like >= 3:
        tag = "PPT多"
    elif ppt_like >= 1:
        tag = "混着"
    else:
        tag = "桌面多"
    print(f"{d:25s} 总{len(files):>3}张  PPT样{ppt_like}/{sample_count}  [{tag}]")
