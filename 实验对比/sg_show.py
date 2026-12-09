import json
m = json.load(open(r"D:\AAA_Courses\软件工程概论\软件工程课件_discarded\_discard_manifest.json", encoding="utf-8"))
for i in m["items"]:
    if i["folder"] == "13_2026-11-24第5-7节":
        print(f"{i['file']:<14} [{i['label']:<14}] {i['reason']:<35} bright={i['bright_center']:.3f} gap={i['edge_center_gap']:.3f}")
