"""
长江雨课堂 PPT 图片抓取 — Playwright (channel=msedge)
关键修复：
  - viewport=None 不强制改窗口大小
  - 禁用 automation 特征，避免被雨课堂识别成机器人刷新
  - 登录检测多态 (VALID / ON_LOGIN / WAIT_REDIRECT)
  - 每个导航都等 networkidle 再抓
  - 跳过已下载的课，断点续跑
"""
import asyncio, json, os, re, time
from pathlib import Path
from playwright.async_api import async_playwright

OUTPUT_DIR = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
COOKIE_FILE = OUTPUT_DIR / "cookies.json"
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


async def detect_login_state(page):
    """多态登录检测"""
    url = page.url
    if "studentLog" in url or "lesson" in url or "classroom" in url:
        # 再确认一下有课程标题
        try:
            await page.wait_for_selector("text=计算机网络", timeout=2000)
            return "VALID"
        except:
            pass
    if "login" in url.lower() or "passport" in url.lower() or "wechat" in url.lower():
        return "ON_LOGIN"
    if "changjiang.yuketang.cn/web?" in url and "student" not in url and "m/v2" not in url:
        return "ON_LOGIN"
    # 可能在重定向中
    return "WAIT_REDIRECT"


async def wait_for_page_stable(page, timeout=15000):
    """导航后等页面真正稳定"""
    try:
        await page.wait_for_load_state("domcontentloaded", timeout=timeout)
    except:
        pass
    try:
        await page.wait_for_load_state("networkidle", timeout=timeout)
    except:
        pass
    await page.wait_for_timeout(1500)


async def handle_login(context, page):
    """
    登录处理：只 goto 一次，然后等用户扫码
    不循环 goto 避免触发雨课堂反爬刷新
    """
    state = await detect_login_state(page)
    print(f"  登录状态: {state}, URL: {page.url}")

    if state == "VALID":
        print("  ✅ 已登录")
        # 保存 cookies
        cookies = await context.cookies()
        with open(COOKIE_FILE, "w", encoding="utf-8") as f:
            json.dump(cookies, f, indent=2, ensure_ascii=False)
        return True

    # 需要登录 — 等用户扫码
    print("\n" + "="*50)
    print("⚠️ 需要登录！")
    print("👉 请在弹出的 Edge 窗口里用微信扫码")
    print("👉 扫完后告诉我，我继续抓 PPT")
    print("="*50 + "\n")

    # 等 2 分钟让用户扫码
    for i in range(120):
        await page.wait_for_timeout(1000)
        s = await detect_login_state(page)
        if s == "VALID":
            print(f"  ✅ 登录成功（等待 {i+1}s）")
            cookies = await context.cookies()
            with open(COOKIE_FILE, "w", encoding="utf-8") as f:
                json.dump(cookies, f, indent=2, ensure_ascii=False)
            return True

    print("  ❌ 超时没登录")
    return False


async def grab_lesson(page, context, act_id, cw_id, lesson_title):
    safe_title = sanitize_filename(lesson_title)
    lesson_dir = OUTPUT_DIR / safe_title

    # 断点续跑：如果已有 ≥ 5 张图就跳过
    if lesson_dir.exists():
        existing = list(lesson_dir.glob("P*"))
        if len(existing) >= 5:
            print(f"   ⏭️  已有 {len(existing)} 张，跳过")
            return len(existing)

    lesson_dir.mkdir(parents=True, exist_ok=True)

    report_url = f"{BASE}/v2/web/student-lesson-report/{CLASSROOM_ID}/{cw_id}/{act_id}"
    print(f"\n📖 {safe_title}")

    # 只 goto 一次，等稳定
    try:
        await page.goto(report_url, wait_until="domcontentloaded", timeout=30000)
    except Exception as e:
        print(f"   ❌ 导航失败: {e}")
        return 0

    await wait_for_page_stable(page, timeout=20000)

    # 检查登录态
    state = await detect_login_state(page)
    if state != "VALID":
        print(f"   ❌ 被踢回去了 (state={state})")
        return 0

    # 抓 PPT 缩略图
    slides = await page.evaluate("""() => {
        const imgs = Array.from(document.querySelectorAll('img.cover'));
        const out = [];
        const seen = new Set();
        for (const img of imgs) {
            let src = img.src || '';
            const key = src.split('?')[0];
            if (seen.has(key)) continue;
            seen.add(key);
            out.push({
                src,
                alt: img.alt || '',
                title: img.closest('div')?.querySelector('.el-tooltip')?.innerText || ''
            });
        }
        return out;
    }""")

    if not slides:
        # 可能雨课堂把图片换成其他选择器了 — 截图保存页面看看
        print(f"   ⚠️ 没找到 img.cover — 截图存 _page.png")
        try:
            await page.screenshot(path=str(lesson_dir / "_page.png"), full_page=True)
        except:
            pass
        # 把页面上所有 img 都抓一遍
        all_imgs = await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('img'))
                .map(i => i.src)
                .filter(s => s && s.includes('yuketang'));
        }""")
        if all_imgs:
            print(f"   📌 发现 {len(all_imgs)} 张 yuketang CDN 图")
            slides = [{"src": s, "alt": ""} for s in all_imgs]
        else:
            return 0

    print(f"   🎯 {len(slides)} 张缩略图")

    # 下载
    count = 0
    for i, slide in enumerate(slides):
        src = slide["src"]
        orig_url = re.sub(r'\?imageView2.*$', '', src) if src else src

        # 猜扩展名
        ext = ".jpg"
        if ".png" in orig_url.lower(): ext = ".png"
        elif ".webp" in orig_url.lower(): ext = ".webp"

        fname = f"P{i:02d}{ext}"
        fpath = lesson_dir / fname

        try:
            resp = await context.request.get(orig_url)
            if resp.ok:
                data = await resp.body()
                if len(data) > 100:
                    with open(fpath, "wb") as f:
                        f.write(data)
                    count += 1
                    if count == 1 or count % 20 == 0 or count == len(slides):
                        print(f"    ✅ {fname} ({len(data)//1024}KB)")
            else:
                # 退回缩略图
                resp2 = await context.request.get(src)
                if resp2.ok:
                    data = await resp2.body()
                    if len(data) > 100:
                        with open(fpath, "wb") as f:
                            f.write(data)
                        count += 1
        except Exception as e:
            if i < 3:
                print(f"    ⚠️ 下载异常: {e}")

    print(f"   📥 共 {count} 张")
    return count


async def main():
    print("=" * 60)
    print("🌊 长江雨课堂 PPT 图片抓取")
    print(f"📂 输出: {OUTPUT_DIR}")
    print("=" * 60)

    total_start = time.time()
    grand_total = 0

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            channel="msedge",
            args=[
                "--no-default-browser-check",
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
            ],
        )

        # 关键：viewport=None 让 Playwright 不强制改窗口大小
        context = await browser.new_context(
            viewport=None,
            no_viewport=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
        )

        # 隐藏 automation 特征
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        """)

        page = await context.new_page()

        # 加载已有 cookies
        if COOKIE_FILE.exists():
            with open(COOKIE_FILE, "r", encoding="utf-8") as f:
                cookies = json.load(f)
            if cookies:
                await context.add_cookies(cookies)
                print(f"🍪 加载 {len(cookies)} 个 cookies")

        # 进首页（只 goto 一次）
        login_url = f"{BASE}/v2/web/studentLog/{CLASSROOM_ID}?university_id=2627&platform_id=3&classroom_id={CLASSROOM_ID}"
        await page.goto(login_url, wait_until="domcontentloaded", timeout=30000)
        await wait_for_page_stable(page)

        ok = await handle_login(context, page)
        if not ok:
            print("❌ 没登录就退出了")
            await browser.close()
            return

        # 抓课
        for idx, (act_id, cw_id, title) in enumerate(LESSONS):
            print(f"\n[{idx+1}/{len(LESSONS)}]", end="")
            try:
                n = await grab_lesson(page, context, act_id, cw_id, title)
                grand_total += n
            except Exception as e:
                print(f" 💥 {e}")

        elapsed = time.time() - total_start
        print(f"\n🏁 完成！{grand_total} 张 / {elapsed:.0f}s → {OUTPUT_DIR}")
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
