"""筛出每节课里最好的 PPT 图解（浅色底、高对比度）"""
import os, json, shutil
from PIL import Image
import numpy as np

root = r"D:\AAA_Courses\现代操作系统\operating_sys_ppt_downloaded"
out_root = r"D:\AAA_Courses\现代操作系统\os_review_materials\关键图解"
os.makedirs(out_root, exist_ok=True)

summary = []
for d in sorted(os.listdir(root)):
    dp = os.path.join(root, d)
    if not os.path.isdir(dp):
        continue
    files = sorted([f for f in os.listdir(dp) if f.endswith(".jpg")])
    if not files:
        continue

    # 给每张打分：mean 高（浅色 PPT 底）+ std 高（有文字/对比）= 好图
    scored = []
    for f in files:
        fp = os.path.join(dp, f)
        try:
            img = Image.open(fp).convert("L")
            arr = np.array(img)
            mean = arr.mean()
            std = arr.std()
            # 打分：mean 在 140-220（浅底）且 std>30（有内容）
            score = mean * std if 140 <= mean <= 230 and std > 25 else 0
            scored.append((score, f, mean, std))
        except Exception:
            pass

    # 取 top 5
    scored.sort(reverse=True)
    top = [s for s in scored[:5] if s[0] > 0]
    
    copied = []
    for rank, (score, fname, mean, std) in enumerate(top, 1):
        src = os.path.join(dp, fname)
        # 重命名：课号_排序_原名
        prefix = d.split("第")[0].replace("-", "")[:4]  # 20260901 → 简化
        new_name = f"{prefix}_{rank:02d}_{fname}"
        dst = os.path.join(out_root, new_name)
        shutil.copy2(src, dst)
        copied.append({"rank": rank, "file": new_name, "mean": round(mean), "std": round(std)})

    summary.append({"folder": d, "total": len(files), "key_slides": copied})
    print(f"{d:25s} 选 {len(copied)} 张")

with open(os.path.join(out_root, "_key_slides.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

total = sum(len(s["key_slides"]) for s in summary)
print(f"\n共选 {total} 张关键 PPT 图解")
