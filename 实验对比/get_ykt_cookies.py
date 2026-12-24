"""Extract full cookies (including HttpOnly sessionid) from Yuketang browser."""
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context()
        page = await ctx.new_page()
        await page.goto(
            'https://changjiang.yuketang.cn/v2/web/studentLog/25011003',
            wait_until='networkidle',
            timeout=30000
        )

        cookies = await ctx.cookies()
        for c in cookies:
            name = c['name']
            val = c['value'][:50] + ('...' if len(c['value']) > 50 else '')
            print(f"{name}={val}  [{c['domain']}] httpOnly={c['httpOnly']}")

        # Also try courseware API with these cookies
        import requests
        s = requests.Session()
        cookie_str = '; '.join(f"{c['name']}={c['value']}" for c in cookies)
        s.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Cookie': cookie_str,
        })

        cd = 25011003
        cw_id = '1766350695030377472'

        print("\n--- Testing APIs ---")
        r = s.get(
            f'https://changjiang.yuketang.cn/v2/api/web/courseware/{cw_id}',
            params={'classroom_id': cd, 'role': 5}
        )
        print(f"courseware: {r.status_code} | {r.text[:500]}")

        r = s.get(
            f'https://changjiang.yuketang.cn/v2/api/web/logs/learn/{cd}',
            params={'actype': 14, 'page': 0, 'offset': 50, 'sort': -1}
        )
        print(f"logs: {r.status_code} | {r.text[:300]}")

        await browser.close()

asyncio.run(main())
