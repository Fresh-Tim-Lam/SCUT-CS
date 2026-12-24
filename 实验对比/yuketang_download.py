"""
纯 requests 下载：读取 cookies → 进每堂课回放页抓 img.cover URL → 下载
零弹窗，完全后台
"""
import json, re, time, requests
from pathlib import Path

OUTPUT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
OUTPUT.mkdir(parents=True, exist_ok=True)
COOKIE_FILE = OUTPUT / "cookies.json"
CLASSROOM_ID = 25011003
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

def sanitize_filename(name):
    return re.sub(r'[\\/:*?"<>|]', "_", name)

def load_session():
    """从 cookies.json 构造 requests.Session"""
    if not COOKIE_FILE.exists():
        raise SystemExit(f"❌ 没找到 cookies.json — 请先运行 yuketang_login_only.py")
    with open(COOKIE_FILE, "r", encoding="utf-8") as f:
        cookies = json.load(f)
    print(f"🍪 加载 {len(cookies)} 个 cookies")

    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Referer": f"{BASE}/v2/web/studentLog/{CLASSROOM_ID}",
    })

    for c in cookies:
        s.cookies.set(c["name"], c["value"], domain=c.get("domain", ""), path=c.get("path", "/"))

    # 验证登录
    r = s.get(f"{BASE}/v2/web/studentLog/{CLASSROOM_ID}", allow_redirects=True)
    if "login" in r.url.lower() or "passport" in r.url.lower():
        print(f"❌ Cookies 失效了 — 被重定向到 {r.url}")
        return None
    print(f"✅ Session 有效 ({r.status_code})")
    return s

def extract_image_urls(html_text):
    """从回放页 HTML 提取所有 PPT 缩略图 URL"""
    urls = []
    seen = set()

    # 模式1: <img class="cover" src="...">
    for m in re.finditer(r'<img[^>]+class="[^"]*cover[^"]*"[^>]+src="([^"]+)"', html_text):
        url = m.group(1)
        key = url.split("?")[0]
        if key not in seen:
            seen.add(key)
            urls.append(url)

    # 模式2: qn-sx.yuketang.cn 上的图片
    if not urls:
        for m in re.finditer(r'(https?://[^"\'\s>]+qn[^"\'\s>]+\.(?:jpg|jpeg|png|webp)[^"\'\s>]*)', html_text, re.I):
            url = m.group(1)
            key = url.split("?")[0]
            if key not in seen:
                seen.add(key)
                urls.append(url)

    return urls

def grab_lesson(s, act_id, cw_id, lesson_title):
    safe = sanitize_filename(lesson_title)
    lesson_dir = OUTPUT / safe

    # 断点续跑
    if lesson_dir.exists():
        existing = list(lesson_dir.glob("P*"))
        if len(existing) >= 3:
            print(f"   ⏭️  已有 {len(existing)} 张，跳过")
            return len(existing)

    lesson_dir.mkdir(parents=True, exist_ok=True)

    url = f"{BASE}/v2/web/student-lesson-report/{CLASSROOM_ID}/{cw_id}/{act_id}"
    print(f"\n📖 {safe}")

    try:
        r = s.get(url, timeout=15)
        if r.status_code >= 400:
            print(f"   ❌ HTTP {r.status_code}")
            return 0
        if "login" in r.url.lower():
            print(f"   ❌ 被踢回登录")
            return 0
    except Exception as e:
        print(f"   ❌ 请求失败: {e}")
        return 0

    # 提取图片 URL
    img_urls = extract_image_urls(r.text)
    if not img_urls:
        # 把 HTML 存下来看看
        (lesson_dir / "_page.html").write_text(r.text[:50000], encoding="utf-8")
        print(f"   ⚠️ 没找到图（HTML存了）")
        return 0

    print(f"   🎯 {len(img_urls)} 张")

    # 下载
    count = 0
    for i, src in enumerate(img_urls):
        orig_url = re.sub(r'\?imageView2.*$', '', src)
        ext = ".jpg"
        if ".png" in orig_url.lower(): ext = ".png"
        elif ".webp" in orig_url.lower(): ext = ".webp"

        fpath = lesson_dir / f"P{i:02d}{ext}"
        try:
            r = s.get(orig_url, timeout=10)
            if r.ok and len(r.content) > 100:
                fpath.write_bytes(r.content)
                count += 1
        except:
            pass

    print(f"   📥 {count}/{len(img_urls)}")
    return count

def main():
    print("=" * 60)
    print("🌊 纯后台 PPT 图片下载")
    print(f"📂 {OUTPUT}")
    print("=" * 60)

    s = load_session()
    if not s:
        return

    grand = 0
    t0 = time.time()

    for idx, (act_id, cw_id, title) in enumerate(LESSONS):
        print(f"[{idx+1}/{len(LESSONS)}]", end="")
        try:
            n = grab_lesson(s, act_id, cw_id, title)
            grand += n
        except Exception as e:
            print(f" 💥 {e}")
        time.sleep(0.5)

    print(f"\n🏁 {grand} 张 / {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
