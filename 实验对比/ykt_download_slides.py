import json, re, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

RAW = Path(r"D:\AAA_Courses\实验对比\ykt_slides_urls_raw.json")
OUT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")

TITLES = {
    "1833036268998364800": "实验相关_路由器的基本操作",
    "1830080632148816384": "实验2_报文抓取和协议分析",
    "1827235921620730624": "第七章_应用层_2",
    "1825787230183785728": "第六章_传输层_3",
    "1822160928780413952": "第六章_传输层_2",
    "1820713883917750912": "第六章_传输层_1",
    "1815639939854528384": "第五章_网络层_Part3_其他",
    "1812011540200359296": "第五章_网络层_Part2_路由选择_2",
    "1810562066760547968": "第五章_网络层_Part2_路由选择_1",
    "1805490076126980608": "第五章_Part1_IPv4续_IPv6",
    "1801865687519086976": "第五章_Part1_IPv4协议_续",
    "1800415299402377344": "第四章_MAC2剩_第五章Part1",
    "1792446415814269312": "第四章_介质访问控制子层_1&2",
    "1785197964001288448": "第四章_介质访问控制子层_1",
    "1780122271517092096": "第3章_数据链路层_2",
    "1778670764662011776": "第3章_数据链路层_1",
    "1777228567307629184": "第2章_物理层_2_续",
    "1775045717606924288": "第2章_物理层_2",
    "1771415993358078592": "第1章_绪论_2",
    "1766350695030377472": "第1章_绪论_1&2",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    "Referer": "https://changjiang.yuketang.cn/",
}


def safe(name):
    return re.sub(r'[\\/:*?"<>|]', "_", name)


def dl_one(url, path: Path):
    if path.exists() and path.stat().st_size > 1000:
        return ("skip", 0)
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.ok and len(r.content) > 500:
                path.write_bytes(r.content)
                return ("ok", len(r.content))
        except Exception:
            pass
        time.sleep(1)
    return ("fail", 0)


def main():
    data = json.loads(RAW.read_text(encoding="utf-8"))
    tasks = []
    for cw, urls in data.items():
        title = safe(TITLES.get(cw, cw))
        d = OUT / title
        d.mkdir(parents=True, exist_ok=True)
        for i, u in enumerate(urls):
            # 保留原文件名语义：cover###_timestamp.jpg -> P001_cover###.jpg 之类？简单起 P001.jpg
            tasks.append((u, d / f"P{i+1:03d}.jpg"))

    print(f"总任务 {len(tasks)}")
    ok = skip = fail = 0
    bytes_total = 0
    fails = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(dl_one, u, p): (u, p) for u, p in tasks}
        for idx, fut in enumerate(as_completed(futs), 1):
            u, p = futs[fut]
            status, n = fut.result()
            if status == "ok":
                ok += 1
                bytes_total += n
            elif status == "skip":
                skip += 1
            else:
                fail += 1
                fails.append(str(p))
            if idx % 50 == 0:
                print(f"  {idx}/{len(tasks)} ok={ok} skip={skip} fail={fail}")
    print(f"完成: ok={ok} skip={skip} fail={fail} 共 {bytes_total/1024/1024:.1f} MB")
    if fails:
        print("失败样例:", fails[:10])


if __name__ == "__main__":
    main()
