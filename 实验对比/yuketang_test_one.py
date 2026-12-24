"""单课快速测试：滚动后能抓到多少张 img.cover"""
import asyncio, json, re, time
from pathlib import Path
from playwright.async_api import async_playwright

CDP_URL = "http://127.0.0.1:9222"
CLASSROOM_ID = 25011003
BASE = "https://changjiang.yuketang.cn"

# 测第 1 章
ACT = "33737689"
CW = "1766350695030377472"
TITLE = "第1章_绪论_1&2"

OUT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images\DEBUG_" + TITLE)
OUT.mkdir(parents=True, exist_ok=True)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(CDP_URL)
        ctx = browser.contexts[0]
        page = ctx.pages[0]

        url = f"{BASE}/v2/web/student-lesson-report/{CLASSROOM_ID}/{CW}/{ACT}"
        print(f"导航: {url}")
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(5000)

        # 截图看当前状态
        await page.screenshot(path=str(OUT / "1_after_nav.png"), full_page=False)
        print("📸 1_after_nav.png 已存")

        # 先统计当前所有 img
        all_imgs_before = await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('img')).map(i => ({
                cls: i.className,
                alt: i.alt,
                w: i.naturalWidth, h: i.naturalHeight,
                src: i.src.slice(0, 150)
            }));
        }""")
        print(f"\n=== 导航后 img 统计 ===")
        print(f"总 img: {len(all_imgs_before)}")
        classes = {}
        for im in all_imgs_before:
            cls = im['cls'] or '(no class)'
            classes[cls] = classes.get(cls, 0) + 1
        for cls, n in sorted(classes.items()):
            print(f"  class='{cls}': {n}")

        # 滚动
        print("\n=== 滚动加载 ===")
        scrolled = await page.evaluate("""async () => {
            let total = 0;
            // 先找所有可滚动容器
            const allScrollables = [];
            for (const el of document.querySelectorAll('*')) {
                const style = getComputedStyle(el);
                if ((style.overflowY === 'scroll' || style.overflowY === 'auto') && el.scrollHeight > el.clientHeight + 50) {
                    allScrollables.push(el);
                }
            }
            for (const s of allScrollables) {
                let h = 0;
                for (let i = 0; i < 20; i++) {
                    s.scrollTop += 200;
                    await new Promise(r => setTimeout(r, 200));
                    if (s.scrollTop === h) break;
                    h = s.scrollTop;
                    total++;
                }
            }
            return { scrollables: allScrollables.length, scrolls: total };
        }""")
        print(f"滚动容器: {scrolled}")

        await page.wait_for_timeout(3000)

        # 再截图
        await page.screenshot(path=str(OUT / "2_after_scroll.png"), full_page=False)
        print("📸 2_after_scroll.png")

        # 再统计
        all_imgs_after = await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('img')).map(i => ({
                cls: i.className,
                w: i.naturalWidth, h: i.naturalHeight,
                src: i.src.slice(0, 200)
            }));
        }""")
        print(f"\n=== 滚动后 img 统计 ===")
        print(f"总 img: {len(all_imgs_after)}")

        # 大尺寸图（真实 PPT）
        big_imgs = [i for i in all_imgs_after if i['w'] > 200 and i['h'] > 200]
        print(f"大尺寸图(>200x200): {len(big_imgs)}")
        for im in big_imgs[:5]:
            print(f"  {im['cls']} {im['w']}x{im['h']} {im['src'][:80]}")

        # 存所有 img URL 到 JSON
        with open(OUT / "all_imgs.json", "w", encoding="utf-8") as f:
            json.dump(all_imgs_after, f, indent=2, ensure_ascii=False)
        print(f"\n💾 全部 img URL 存到 all_imgs.json")

        await browser.close()
        print("🔚 done")

asyncio.run(main())
