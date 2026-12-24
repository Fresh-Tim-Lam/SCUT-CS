# -*- coding: utf-8 -*-
"""
从华工百步梯学堂录播课抓取 PPT 幻灯片截图
课程：操作系统 course_id=78354（杨灿老师）

流程：
1. catalogue API → 所有 sub_id
2. 每节课 search-ppt API → pptimgurl 列表
3. 批量下载
"""
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote

import requests

# === 配置 ===
BASE = "https://video.jw.scut.edu.cn"
COURSE_ID = "78354"
OUT_ROOT = Path(r"D:\AAA_Courses\现代操作系统\operating_sys_ppt_downloaded")

# 从浏览器 document.cookie 原样复制（过期需重新抓）
COOKIE_STR = (
    "JWTUser=%7B%22account%22%3A%22202435450066%22%2C%22id%22%3A654806%2C%22tenant_id%22%3A21%7D; "
    "login_cmc_id=85b1e101741f790541ee0491143a8be1; "
    "login_cmc_tid=c48a55456fb2fa3b38f710fedc028e07; "
    "group_code=2291000000; "
    "login_cmc_url=https%3A%2F%2Fvideo.jw.scut.edu.cn%2Fcasapi%2Findex.php%3Fr%3Dauth%2Flogin%2Flogin2291000000.html; "
    "login_cmc_type=2; cmc_version=v3; "
    "_token=6036401a0c67a19c0fd59609a40e620d4ff6798ac6e3abc9ba14bcd57cf75029a%3A2%3A%7Bi%3A0%3Bs%3A6%3A%22_token%22%3Bi%3A1%3Bs%3A505%3A%22eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2NvdW50IjoiMjAyNDM1NDUwMDY2IiwiY21jR3JvdXBDb2RlIjoiMjI5MTAwMDAwMCIsImNtY0dyb3VwSWQiOiI2MDg1MGFmODZjZTFiYzc2YjViZDJiMjMxMzE2NTJlZiIsImN1cnJlbnRSb2xlIjoic3R1ZGVudCIsImV4cCI6MTc5Nzk0NTk4NSwibG9naW5UeXBlIjoiZGVmYXVsdCIsIm1yb2xlcyI6W3siY29kZSI6InN0dWRlbnQiLCJpZCI6MTUsImlzaW5zcGVjdGlvbiI6LTF9XSwicGFzc3dvcmQiOiI1ZjVjN2VkMjhiNmJjNjhhNTY3ZTllMWQzNTFlZWRlMiIsInJlYWxuYW1lIjoi5p6X5aSp5L2RIiwic3ViIjo2NTQ4MDYsInRlbmFudF9pZCI6MjF9.VQom_kdaMsqWn6teokCpyNue9vJwONoHwAolHpYk71k%22%3B%7D; "
    "locale=zh_cn"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/142.0.7444.235 Safari/537.36",
    "Cookie": COOKIE_STR,
    "Referer": f"{BASE}/livingroom?course_id={COURSE_ID}",
    "Accept": "application/json, text/plain, */*",
}


def session():
    s = requests.Session()
    s.headers.update(HEADERS)
    return s


def fetch_catalogue(s: requests.Session):
    """获取所有课程目录"""
    url = f"{BASE}/courseapi/v2/course/catalogue?course_id={COURSE_ID}"
    r = s.get(url, timeout=15)
    r.raise_for_status()
    data = r.json()["result"]["data"]
    results = []
    for item in data:
        content = {}
        try:
            content = json.loads(item.get("content", "{}"))
        except Exception:
            pass
        api_pass = content.get("api_pass", {})
        results.append({
            "sub_id": item["sub_id"],
            "title": item["title"],
            "ppt_guid": api_pass.get("ppt", ""),
            "ppt_status": api_pass.get("ppt_status", ""),
        })
    return results


def fetch_ppt_list(s: requests.Session, sub_id: str):
    """获取某节课的 PPT 列表"""
    url = f"{BASE}/pptnote/v1/schedule/search-ppt"
    params = {"course_id": COURSE_ID, "sub_id": sub_id, "page": 1, "per_page": 100}
    r = s.get(url, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    if data.get("code") != 0:
        return []
    ppt_items = []
    for item in data.get("list", []):
        try:
            content = json.loads(item.get("content", "{}"))
            url = content.get("pptimgurl", "")
            if url:
                ppt_items.append({
                    "url": url,
                    "created": item.get("created", 0),
                    "status": item.get("status", ""),
                })
        except Exception:
            pass
    # 按时间戳排序
    ppt_items.sort(key=lambda x: x["created"])
    return ppt_items


def sanitize_folder(name: str) -> str:
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip()


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    sess = session()

    # 1. 目录
    print("=== 1. 获取课程目录 ===")
    courses = fetch_catalogue(sess)
    finished = [c for c in courses if c["ppt_status"] == "finished" and c["ppt_guid"]]
    print(f"  总课数：{len(courses)}")
    print(f"  PPT finished：{len(finished)}")
    print()

    manifest = {"courses": [], "downloaded": 0, "failed": 0}

    # 2. 每节课
    for c in finished:
        sub_id = c["sub_id"]
        title = c["title"]
        folder = sanitize_folder(title)
        out_dir = OUT_ROOT / folder
        out_dir.mkdir(parents=True, exist_ok=True)

        print(f"=== {title} (sub_id={sub_id}) ===")

        ppt_list = fetch_ppt_list(sess, sub_id)
        print(f"  PPT 幻灯片数：{len(ppt_list)}")

        course_rec = {"title": title, "sub_id": sub_id, "slides": len(ppt_list), "files": []}

        for idx, ppt in enumerate(ppt_list, 1):
            url = ppt["url"]
            fname = f"page_{idx:03d}.jpg"
            fpath = out_dir / fname

            if fpath.exists() and fpath.stat().st_size > 1000:
                print(f"    [{idx}/{len(ppt_list)}] 已存在，跳过")
                manifest["downloaded"] += 1
                course_rec["files"].append(fname)
                continue

            try:
                img_resp = sess.get(url, timeout=30, stream=True)
                img_resp.raise_for_status()
                with open(fpath, "wb") as f:
                    for chunk in img_resp.iter_content(8192):
                        f.write(chunk)
                size_kb = fpath.stat().st_size / 1024
                print(f"    [{idx}/{len(ppt_list)}] {fname}  {size_kb:.0f} KB")
                manifest["downloaded"] += 1
                course_rec["files"].append(fname)
            except Exception as e:
                print(f"    [{idx}/{len(ppt_list)}] 失败：{e}")
                manifest["failed"] += 1

            time.sleep(0.2)  # 礼貌

        manifest["courses"].append(course_rec)
        print()

    # 3. 写 manifest
    mf_path = OUT_ROOT / "_manifest.json"
    with open(mf_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print("=" * 60)
    print(f"完成！下载 {manifest['downloaded']} 张，失败 {manifest['failed']} 张")
    print(f"输出目录：{OUT_ROOT}")
    print(f"清单：{mf_path}")


if __name__ == "__main__":
    main()
