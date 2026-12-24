"""抓 background-image 风格的 PPT 缩略图"""
import asyncio, json, re
from pathlib import Path
from playwright.async_api import async_playwright

CDP_URL = "http://127.0.0.1:9222"
CLASSROOM_ID = 25011003
BASE = "https://changjiang.yuketang.cn"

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
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(5000)

        # 滚动左侧缩略图列表
        await page.evaluate("""async () => {
            // 先找到左侧缩略图容器
            // 看截图：左侧是一列 P23, P23, P24 的卡片
            // 试着滚各种可能的容器
            const candidates = [];
            document.querySelectorAll('*').forEach(el => {
                const style = getComputedStyle(el);
                if ((style.overflowY === 'auto' || style.overflowY === 'scroll')) {
                    if (el.scrollHeight > el.clientHeight + 100) {
                        candidates.push(el);
                    }
                }
            });
            // 滚 5 次
            for (const c of candidates.slice(0, 5)) {
                for (let i = 0; i < 10; i++) {
                    c.scrollTop += 200;
                    await new Promise(r => setTimeout(r, 150));
                }
                c.scrollTop = 0;
                await new Promise(r => setTimeout(r, 200));
            }
        }""")
        await page.wait_for_timeout(2000)

        # 抓所有 background-image
        bgs = await page.evaluate("""() => {
            const result = [];
            document.querySelectorAll('*').forEach(el => {
                const bg = getComputedStyle(el).backgroundImage;
                if (bg && bg.includes('url(') && bg !== 'none') {
                    const match = bg.match(/url\\(["']?(https?:\\/\\/[^"')]+)["']?\\)/);
                    if (match) {
                        const url = match[1];
                        if (url.includes('yuketang') || url.includes('qn-s') || url.includes('cover')) {
                            const rect = el.getBoundingClientRect();
                            result.push({
                                url: url,
                                w: Math.round(rect.width),
                                h: Math.round(rect.height),
                                cls: el.className?.toString?.() || '',
                                text: el.parentElement?.innerText?.slice(0, 60) || ''
                            });
                        }
                    }
                }
            });
            return result;
        }""")

        print(f"找到 {len(bgs)} 个 background-image:")
        for b in bgs:
            print(f"  {b['w']}x{b['h']} cls={b['cls'][:40]}")
            print(f"    {b['url'][:100]}")
            print(f"    text: {b['text'][:50]}")

        with open(OUT / "bg_images.json", "w", encoding="utf-8") as f:
            json.dump(bgs, f, indent=2, ensure_ascii=False)
        print(f"\n💾 存到 bg_images.json")

        # 下载前 10 张测试
        count = 0
        for b in bgs:
            if count >= 10: break
            url = b['url']
            orig = re.sub(r'\?imageView2.*$', '', url)
            try:
                resp = await ctx.request.get(orig)
                if resp.ok:
                    data = await resp.body()
                    fname = f"bg_{count:02d}_{b['w']}x{b['h']}.jpg"
                    (OUT / fname).write_bytes(data)
                    print(f"✅ {fname} ({len(data)//1024}KB)")
                    count += 1
            except:
                pass

        await browser.close()

asyncio.run(main())
