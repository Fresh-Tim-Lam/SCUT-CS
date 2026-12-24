"""
用已验证的 cookies 打移动端 API /m/v2/lesson/student/{cw_id}/overview
直接拿到所有 PPT 缩略图 URL，批量下载
"""
import requests, json, re, time, os
from pathlib import Path

OUTPUT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
OUTPUT.mkdir(parents=True, exist_ok=True)

# 已验证有效的 cookies（从之前 Playwright 会话保存）
COOKIES = {
    "uv_id": "2627",
    "university_id": "2627",
    "platform_id": "3",
    "classroomId": "25011003",
    "classroom_id": "25011003",
    "csrftoken": "7kOjT6Wyd7VZ7atvkYnwiQqBvnJ0XOhS",
    "django_language": "zh-cn",
    "xtbz": "ykt",
    "platform_type": "1",
}

BASE = "https://changjiang.yuketang.cn"

LESSONS = [
    ("36332391", "1833036268998364800", "实验相关_路由器的基本操作"),
    ("36183950", "1830080632148816384", "实验2_报文抓取和协议分析"),
    ("36116242", "1827235921620730624", "第七章_应用层_2"),
    ("36045224", "1825787230183785728", "第六章_传输层_3"),
    ("35921242", "1822160928780413952", "第六章_传输层_2"),
    ("35847572", "1820713883917750912", "第六章_传输层_1"),
    ("35643851", "1815639939854528384", "第五章_网络层_Part3_其他"),
    ("35503163", "1812011540200359296", "第五章_网络层_Part2_路由选择_2"),
    ("35425916", "1810562066760547968", "第五章_网络层_Part2_路由选择_1"),
    ("35200030", "1805490076126980608", "第五章_Part1_IPv4续_IPv6"),
    ("35052298", "1801865687519086976", "第五章_Part1_IPv4协议_续"),
    ("34968051", "1800415299402377344", "第四章_MAC2剩_第五章Part1"),
    ("34576527", "1792446415814269312", "第四章_介质访问控制子层_1&2"),
    ("34401446", "1785197964001288448", "第四章_介质访问控制子层_1"),
    ("34233254", "1780122271517092096", "第3章_数据链路层_2"),
    ("34125188", "1778670764662011776", "第3章_数据链路层_1"),
    ("34091277", "1777228567307629184", "第2章_物理层_2_续"),
    ("33988854", "1775045717606924288", "第2章_物理层_2"),
    ("33876570", "1771415993358078592", "第1章_绪论_2"),
    ("33737689", "1766350695030377472", "第1章_绪论_1&2"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    "Referer": f"{BASE}/v2/web/studentLog/25011003",
    "Accept": "application/json, text/plain, */*",
}


def safe(name):
    return re.sub(r'[\\/:*?"<>|]', "_", name)


def download_lesson(sess, act_id, cw_id, title):
    d = OUTPUT / safe(title)
    d.mkdir(parents=True, exist_ok=True)

    # 打移动端 API
    api_url = f"{BASE}/m/v2/lesson/student/{cw_id}/overview"
    print(f"\n📖 {safe(title)}")
    print(f"   API: {api_url}")

    try:
        r = sess.get(api_url, headers=HEADERS, timeout=15)
        print(f"   Status: {r.status_code}")
    except Exception as e:
        print(f"   ❌ 请求失败: {e}")
        return 0

    if r.status_code != 200:
        # 存错误响应调试
        (d / "_error.html").write_text(r.text[:5000], encoding="utf-8")
        print(f"   ⚠️ 非200，响应存了 _error.html")
        return 0

    # 解析 JSON 或 HTML
    ct = r.headers.get("content-type", "")
    print(f"   Content-Type: {ct}")

    # 存原始响应
    raw_path = d / "_raw.json"
    if "json" in ct:
        raw_path.write_text(r.text, encoding="utf-8")
    else:
        raw_path = d / "_raw.html"
        raw_path.write_text(r.text, encoding="utf-8")

    # 尝试从响应中提取所有图片 URL
    text = r.text
    # 匹配所有 http URL 中包含 yuketang / qn-s / cover 的
    urls = re.findall(r'https?://[^\s"\'<>\\]+(?:yuketang|qn-s|cover|image)[^\s"\'<>\\]*', text)
    # 也匹配 cover 字段
    cover_matches = re.findall(r'"cover"\s*:\s*"(https?://[^"]+)"', text)
    urls = list(set(urls + cover_matches))

    print(f"   🔗 找到 {len(urls)} 个图片 URL")

    if not urls:
        # 看看响应结构
        if "json" in ct:
            try:
                data = r.json()
                print(f"   JSON keys: {list(data.keys()) if isinstance(data, dict) else type(data)}")
                # 递归找所有 URL
                def find_urls(obj, depth=0):
                    found = []
                    if depth > 10: return found
                    if isinstance(obj, str) and obj.startswith("http"):
                        found.append(obj)
                    elif isinstance(obj, dict):
                        for v in obj.values():
                            found.extend(find_urls(v, depth+1))
                    elif isinstance(obj, list):
                        for v in obj:
                            found.extend(find_urls(v, depth+1))
                    return found
                all_urls = find_urls(data)
                ykt_urls = [u for u in all_urls if 'yuketang' in u or 'qn-' in u or 'cover' in u.lower()]
                print(f"   递归找到 {len(all_urls)} URL, 其中 {len(ykt_urls)} 个是课件图")
                urls = ykt_urls
            except:
                pass

    # 下载
    count = 0
    for i, url in enumerate(urls):
        # 去掉 ?imageView2 后缀拿原图
        orig = re.sub(r'\?imageView2.*$', '', url)
        orig = re.sub(r'\?imageMogr.*$', '', orig)

        try:
            resp = sess.get(orig, headers=HEADERS, timeout=15)
            if resp.ok and len(resp.content) > 500:
                ext = ".jpg"
                if ".png" in orig.lower(): ext = ".png"
                elif ".webp" in orig.lower(): ext = ".webp"
                elif ".jpeg" in orig.lower(): ext = ".jpeg"

                fpath = d / f"P{i:03d}{ext}"
                fpath.write_bytes(resp.content)
                count += 1
                if count <= 3 or count % 10 == 0:
                    print(f"    ✅ P{i:03d} ({len(resp.content)//1024}KB)")
        except Exception as e:
            pass

    print(f"   📥 下载 {count}/{len(urls)}")
    return count


def main():
    print("=" * 60)
    print("🌊 移动端 API 抓取 PPT 缩略图")
    print(f"📂 {OUTPUT}")
    print("=" * 60)

    sess = requests.Session()
    for k, v in COOKIES.items():
        sess.cookies.set(k, v, domain=".yuketang.cn")

    # 先验证 session
    r = sess.get(f"{BASE}/v2/api/web/classrooms/25011003?role=5", headers=HEADERS, timeout=10)
    print(f"Session 验证: {r.status_code}")

    grand = 0
    t0 = time.time()
    for idx, (act, cw, title) in enumerate(LESSONS):
        print(f"\n[{idx+1}/{len(LESSONS)}]", end="")
        try:
            n = download_lesson(sess, act, cw, title)
            grand += n
        except Exception as e:
            print(f" 💥 {e}")
        time.sleep(0.5)

    print(f"\n🏁 总计 {grand} 张 / {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
