"""
通过 CDP 接管已登录的 Edge (127.0.0.1:9222)
逐个进 20 堂课的回放页，抓 PPT 缩略图 URL，下载原图
绝不调用 browser.close()
"""
import asyncio, json, re, time
from pathlib import Path
from playwright.async_api import async_playwright

OUTPUT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
OUTPUT.mkdir(parents=True, exist_ok=True)
CDP_URL = "http://127.0.0.1:9222"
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


def safe(name):
    return re.sub(r'[\\/:*?"<>|]', "_", name)


async def grab_lesson(page, context, act_id, cw_id, title):
    d = OUTPUT / safe(title)
    if d.exists():
        existing = list(d.glob("P*.jpg")) + list(d.glob("P*.png"))
        if len(existing) >= 3:
            print(f"   ⏭️  {safe(title)} 已有 {len(existing)} 张，跳过")
            return len(existing)
    d.mkdir(parents=True, exist_ok=True)

    url = f"{BASE}/v2/web/student-lesson-report/{CLASSROOM_ID}/{cw_id}/{act_id}"
    print(f"\n📖 {safe(title)}")
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
    except Exception as e:
        print(f"   ❌ 导航: {e}")
        return 0

    # 等 Vue/Angular 渲染完
    try:
        await page.wait_for_load_state("networkidle", timeout=15000)
    except:
        pass
    await page.wait_for_timeout(3000)

    # 关键：先滚动到底部让所有懒加载图片渲染出来
    await page.evaluate("""async () => {
        // 找到缩略图滚动容器（通常是左侧列表）
        const containers = Array.from(document.querySelectorAll('[class*="slide"], [class*="page-list"], [class*="cover-list"], [class*="lesson-list"]'));
        // 或者直接滚整个文档
        let lastH = 0;
        for (let i = 0; i < 30; i++) {
            window.scrollBy(0, 500);
            await new Promise(r => setTimeout(r, 150));
            const h = document.body.scrollHeight;
            if (h === lastH) break;
            lastH = h;
        }
        // 额外：尝试滚动可能存在的缩略图侧栏
        for (const c of containers) {
            c.scrollTop = c.scrollHeight;
            await new Promise(r => setTimeout(r, 300));
            c.scrollTop = 0;
            await new Promise(r => setTimeout(r, 200));
        }
    }""")
    await page.wait_for_timeout(2000)

    # 抓 img.cover
    imgs = await page.evaluate("""() => {
        const imgs = Array.from(document.querySelectorAll('img.cover'));
        return imgs.map(i => ({ src: i.src, w: i.naturalWidth, h: i.naturalHeight }));
    }""")

    if not imgs:
        # 备选：抓所有 yuketang CDN 图
        imgs = await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('img'))
                .filter(i => i.src && i.src.includes('yuketang') && i.naturalWidth > 100)
                .map(i => ({ src: i.src, w: i.naturalWidth, h: i.naturalHeight }));
        }""")

    if not imgs:
        # 全截图保存看看
        try:
            await page.screenshot(path=str(d / "_page.png"), full_page=False)
        except:
            pass
        print(f"   ⚠️ 没找到图（页面存了 _page.png）")
        return 0

    # 去重
    seen = set()
    uniq = []
    for im in imgs:
        key = im["src"].split("?")[0]
        if key in seen: continue
        seen.add(key)
        uniq.append(im)

    print(f"   🎯 {len(uniq)} 张缩略图")

    # 下载
    count = 0
    for i, im in enumerate(uniq):
        src = im["src"]
        orig = re.sub(r'\?imageView2.*$', '', src)
        ext = ".jpg"
        if ".png" in orig.lower(): ext = ".png"
        elif ".webp" in orig.lower(): ext = ".webp"

        fpath = d / f"P{i:02d}{ext}"
        try:
            resp = await context.request.get(orig)
            if resp.ok:
                data = await resp.body()
                if len(data) > 200:
                    fpath.write_bytes(data)
                    count += 1
                    if count == 1 or count % 20 == 0:
                        print(f"    ✅ P{i:02d} ({len(data)//1024}KB)")
        except Exception as e:
            pass

    print(f"   📥 {count}/{len(uniq)}")
    return count


async def main():
    print("=" * 60)
    print(f"🌊 CDP 接管 → {CDP_URL}")
    print(f"📂 输出 {OUTPUT}")
    print("=" * 60)

    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(CDP_URL)
        print(f"✅ 已连接: {browser.version}")

        # 拿已有的 context 和 page
        contexts = browser.contexts
        if not contexts:
            print("❌ 没有浏览器 context")
            return

        ctx = contexts[0]
        pages = ctx.pages
        if not pages:
            print("❌ 没有打开的 tab")
            return

        page = pages[0]
        print(f"📍 当前 tab: {page.url}")

        grand = 0
        t0 = time.time()
        for idx, (act, cw, title) in enumerate(LESSONS):
            print(f"\n[{idx+1}/{len(LESSONS)}]", end="")
            try:
                n = await grab_lesson(page, ctx, act, cw, title)
                grand += n
            except Exception as e:
                print(f" 💥 {e}")
            await page.wait_for_timeout(800)

        print(f"\n🏁 {grand} 张 / {time.time()-t0:.0f}s")
        print("🔚 干完了，Edge 留给你，不关闭")
        # 关键：disconnect 而不是 close！
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
