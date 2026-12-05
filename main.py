"""Open a page in headless Chromium on a schedule and print what it finds.

Replace `check()` with your own work: scraping a page, taking a screenshot for
a bot command, filling in a form. The browser is started once and every run
gets a fresh context, which is cheaper than starting Chromium each time.
"""

import asyncio
import os
import time
from urllib.parse import urlsplit

from playwright.async_api import Browser, async_playwright

TARGET_URL = os.environ.get("TARGET_URL", "https://example.com")
INTERVAL = int(os.environ.get("INTERVAL_SECONDS", "300"))

_target = urlsplit(TARGET_URL)
if _target.scheme not in ("http", "https") or not _target.hostname:
    raise SystemExit("TARGET_URL must be an http:// or https:// address")
# What the console shows: no login details or query string from the address.
TARGET_LABEL = f"{_target.hostname}{_target.path or '/'}"

# Chromium's own sandbox cannot run inside the app container, which is
# sandboxed already. /dev/shm is small there, so Chromium uses /tmp instead.
LAUNCH_ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]


async def check(browser: Browser) -> None:
    started = time.monotonic()
    context = await browser.new_context()
    try:
        page = await context.new_page()
        await page.goto(TARGET_URL, timeout=30_000)
        title = await page.title()
        screenshot = await page.screenshot()
        print(
            f"{TARGET_LABEL}: title {title[:120]!r}, screenshot {len(screenshot)} bytes, "
            f"{time.monotonic() - started:.1f} s",
            flush=True,
        )
    finally:
        await context.close()


async def main() -> None:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True, args=LAUNCH_ARGS)
        print(f"Chromium {browser.version} started", flush=True)
        while True:
            if not browser.is_connected():
                browser = await playwright.chromium.launch(headless=True, args=LAUNCH_ARGS)
                print("Chromium restarted", flush=True)
            try:
                await check(browser)
            except Exception as error:  # keep the app running, report and retry
                message = str(error).replace(TARGET_URL, TARGET_LABEL).splitlines()[0][:300]
                print(f"check failed: {type(error).__name__}: {message}", flush=True)
            await asyncio.sleep(INTERVAL)


if __name__ == "__main__":
    asyncio.run(main())
