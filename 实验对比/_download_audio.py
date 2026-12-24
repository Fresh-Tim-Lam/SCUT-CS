from pathlib import Path
import requests, time

url = Path(r"D:\AAA_Courses\实验对比\_audio_url.txt").read_text(encoding="utf-8").strip()
out_dir = Path(r"D:\AAA_Courses\计算机网路\yuketang_recordings")
out_dir.mkdir(parents=True, exist_ok=True)
out = out_dir / "第七章_应用层_2_2026-11-26.mp3"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36 Edg/120.0.0.0",
    "Referer": "https://changjiang.yuketang.cn/",
    "Origin": "https://changjiang.yuketang.cn",
}

r = requests.get(url, headers=headers, stream=True, timeout=60)
print("status", r.status_code, "content-type", r.headers.get("Content-Type"), "len", r.headers.get("Content-Length"))
r.raise_for_status()
total = int(r.headers.get("Content-Length") or 0)
done = 0
t0 = time.time()
with open(out, "wb") as f:
    for chunk in r.iter_content(1024 * 256):
        if not chunk:
            continue
        f.write(chunk)
        done += len(chunk)
        if total and done % (1024 * 1024 * 5) < 262144:
            print(f"{done/1048576:.1f}/{total/1048576:.1f} MB  {time.time()-t0:.0f}s", flush=True)
print("saved", out, out.stat().st_size, "bytes", f"{out.stat().st_size/1048576:.1f} MB", f"{time.time()-t0:.0f}s")
