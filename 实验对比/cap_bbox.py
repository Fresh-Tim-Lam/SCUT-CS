# -*- coding: utf-8 -*-
"""核实：题注文字块与图像块的 bbox 是否分离（决定裁切图是否含题注）。"""
import json

cl = json.load(
    open(r"D:\AAA_Courses\实验对比\pipeline_scan_144\数字通信原理\ocr\数字通信原理_content_list.json", encoding="utf-8")
)
for x in cl:
    if not isinstance(x, dict):
        continue
    t = x.get("text") or ""
    tp = x.get("type")
    if tp == "image" or any(k in t for k in ("图4.4.2", "图4.4.3", "图4.5.1", "图4.4.4")):
        print("type=%-8s bbox=%-22s text=%r" % (tp, x.get("bbox"), t[:36]))
