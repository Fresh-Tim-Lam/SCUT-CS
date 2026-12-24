"""
一次性登录脚本：弹独立 Edge 窗口 → 扫码 → 存 cookie → 自动关
之后用纯 requests 下载图片，不再弹任何窗口
"""
import asyncio, json, time
from pathlib import Path
from playwright.async_api import async_playwright

OUTPUT = Path(r"D:\AAA_Courses\计算机网络\yuketang_ppt_images")
OUTPUT.mkdir(parents=True, exist_ok=True)
COOKIE_FILE = OUTPUT / "cookies.json"

async def main():
    print("🔐 登录脚本 — 独立 Edge 窗口")
    print(f"🍪 Cookies 将存到: {COOKIE_FILE}")
    print()

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            channel="msedge",
            args=[
                "--no-default-browser-check",
                "--disable-blink-features=AutomationControlled",
            ],
        )

        context = await browser.new_context(
            viewport=None,
            no_viewport=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
        )
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        """)

        page = await context.new_page()
        url = "https://changjiang.yuketang.cn/v2/web/studentLog/25011003?university_id=2627&platform_id=3&classroom_id=25011003"
        print(f"🌐 正在打开: {url}")
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(2000)

        print(f"📍 当前 URL: {page.url}")

        # 等最多 2 分钟让用户扫码
        print("\n👉 请在弹出的 Edge 窗口里用微信扫码登录")
        print("👉 扫完后等页面自动跳转...")

        logged_in = False
        for i in range(120):
            await page.wait_for_timeout(1000)
            cur = page.url
            if "studentLog" in cur and "25011003" in cur:
                try:
                    await page.wait_for_selector("text=计算机网络", timeout=2000)
                    logged_in = True
                    break
                except:
                    pass
            if i % 10 == 0 and i > 0:
                print(f"   等待中... {i}s (URL: {cur[:60]})")

        if logged_in:
            cookies = await context.cookies()
            with open(COOKIE_FILE, "w", encoding="utf-8") as f:
                json.dump(cookies, f, indent=2, ensure_ascii=False)
            print(f"\n✅ 登录成功！{len(cookies)} 个 cookies 已保存")
            print("🔒 现在关掉 Edge 窗口，开始纯后台下载...")
        else:
            print(f"\n❌ 超时。当前 URL: {page.url}")
            # 保存当前状态截图
            await page.screenshot(path=str(OUTPUT / "login_timeout.png"))
            print("📸 截图已存 login_timeout.png")

        await browser.close()
        print("🔚 Edge 已关闭，不再有任何弹窗")


if __name__ == "__main__":
    asyncio.run(main())
