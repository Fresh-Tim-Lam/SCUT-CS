"""完整 dump 页面，搞清楚缩略图的渲染方式"""
import asyncio, json
from pathlib import Path
from playwright.async_api import async_playwright

CDP_URL = "http://127.0.0.1:9222"
CLASSROOM_ID = 25011003
BASE = "https://changjiang.yuketang.cn"

ACT = "33737689"
CW = "1766350695030377472"
OUT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images\DEBUG_dump")
OUT.mkdir(parents=True, exist_ok=True)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(CDP_URL)
        ctx = browser.contexts[0]
        page = ctx.pages[0]

        url = f"{BASE}/v2/web/student-lesson-report/{CLASSROOM_ID}/{CW}/{ACT}"
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        # 等更久
        await page.wait_for_timeout(8000)

        # 1. 保存完整 HTML
        html = await page.content()
        (OUT / "page.html").write_text(html, encoding="utf-8")
        print(f"📄 page.html: {len(html)} bytes")

        # 2. 截全页
        await page.screenshot(path=str(OUT / "full_page.png"), full_page=False)
        print("📸 full_page.png")

        # 3. 抓所有含"qn"或"yuketang"或"cover"的 URL
        all_urls = await page.evaluate("""() => {
            const urls = new Set();
            
            // <img src=...>
            document.querySelectorAll('img').forEach(i => { if (i.src) urls.add(i.src); });
            
            // <video poster=...>
            document.querySelectorAll('video').forEach(v => { if (v.poster) urls.add(v.poster); });
            
            // 所有 style 标签内容
            document.querySelectorAll('style').forEach(s => {
                const matches = s.textContent.match(/url\\(["']?(https?:\\/\\/[^"')]+)["']?\\)/g) || [];
                matches.forEach(m => {
                    const u = m.match(/url\\(["']?(https?:\\/\\/[^"')]+)["']?\\)/);
                    if (u) urls.add(u[1]);
                });
            });
            
            // inline style 的 background
            document.querySelectorAll('[style*="background"], [style*="url("]').forEach(el => {
                const m = el.style.backgroundImage?.match(/url\\(["']?(https?:\\/\\/[^"')]+)["']?\\)/);
                if (m) urls.add(m[1]);
            });
            
            // data-src / data-original / data-cover
            document.querySelectorAll('[data-src], [data-original], [data-cover], [data-image], [data-background]').forEach(el => {
                ['data-src', 'data-original', 'data-cover', 'data-image', 'data-background'].forEach(attr => {
                    const v = el.getAttribute(attr);
                    if (v && v.startsWith('http')) urls.add(v);
                });
            });
            
            // iframe src
            document.querySelectorAll('iframe').forEach(i => { if (i.src) urls.add(i.src); });
            
            return Array.from(urls);
        }""")

        ykt_urls = [u for u in all_urls if 'yuketang' in u or 'qn-' in u]
        print(f"\n🔗 所有 URL: {len(all_urls)}")
        print(f"🔗 雨课堂 CDN URL: {len(ykt_urls)}")
        for u in ykt_urls:
            print(f"  {u}")

        (OUT / "all_urls.json").write_text(json.dumps(all_urls, indent=2), encoding="utf-8")
        (OUT / "ykt_urls.json").write_text(json.dumps(ykt_urls, indent=2), encoding="utf-8")

        # 4. 列出所有有 cover / slide / thumbnail 相关 class 的元素
        cover_els = await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('*'))
                .filter(el => {
                    const cls = el.className?.toString?.() || '';
                    const id = el.id || '';
                    const dataAttrs = Array.from(el.attributes || []).map(a => `${a.name}=${a.value?.slice(0,30)}`).join(' ');
                    return /cover|slide|thumbnail|page-item|page-list|lesson-|ware-item|card-item/.test(cls) || /cover|slide/.test(id);
                })
                .slice(0, 100)
                .map(el => ({
                    tag: el.tagName,
                    cls: el.className?.toString?.()?.slice(0, 100) || '',
                    id: el.id || '',
                    rect: (() => { const r = el.getBoundingClientRect(); return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)}; })(),
                    bg: getComputedStyle(el).backgroundImage?.slice(0, 200) || '',
                    src: el.src || '',
                    children: el.children.length,
                    text: (el.innerText || '').slice(0, 80)
                }));
        }""")

        print(f"\n🎨 cover/slide 元素: {len(cover_els)}")
        for el in cover_els[:30]:
            print(f"  <{el['tag']}> .{el['cls'][:50]} rect={el['rect']} bg={el['bg'][:60]}")

        (OUT / "cover_elements.json").write_text(json.dumps(cover_els, indent=2, ensure_ascii=False), encoding="utf-8")

        await browser.close()
        print("\n💾 全部存到:", OUT)

asyncio.run(main())
