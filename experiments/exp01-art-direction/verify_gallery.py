#!/usr/bin/env python3
"""Verify gallery.html renders cleanly with zero console errors, broken images, or failed tabs."""
from __future__ import annotations

import functools
import http.server
import json
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

EXP_DIR = Path(__file__).resolve().parent


def main() -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(EXP_DIR))

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(EXP_DIR), **kwargs)
        def log_message(self, format, *args):
            pass

    with socketserver.TCPServer(("127.0.0.1", 0), QuietHandler) as httpd:
        port = httpd.server_address[1]
        th = threading.Thread(target=httpd.serve_forever, daemon=True)
        th.start()

        console_errors = []
        page_errors = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{port}/gallery.html", wait_until="networkidle")
            page.wait_for_timeout(400)

            img_status = page.evaluate("""() => Array.from(document.querySelectorAll('img')).map(i => ({
                src: i.getAttribute('src'),
                ok: i.complete && i.naturalWidth > 0,
                w: i.naturalWidth,
                h: i.naturalHeight
            }))""")

            # Test clicking the Before / After Sheet tab on Card A and then switching back to Final
            page.locator("article[data-dir='A'] .tab-btn").nth(3).click()
            page.wait_for_timeout(150)
            tab_switched = page.locator("#img-A").get_attribute("src")
            page.locator("article[data-dir='A'] .tab-btn").nth(0).click()
            page.wait_for_timeout(150)

            video_src = page.locator("video source").get_attribute("src")
            shot_path = EXP_DIR / "gallery_preview.png"
            page.screenshot(path=str(shot_path), full_page=True)
            browser.close()

        httpd.shutdown()

    broken = [x for x in img_status if not x["ok"]]
    report = {
        "console_errors": console_errors,
        "page_errors": page_errors,
        "images_checked": len(img_status),
        "broken_images": broken,
        "tab_switch_check": tab_switched,
        "video_source": video_src,
        "screenshot": str(shot_path),
    }
    print(json.dumps(report, indent=2))
    assert not console_errors and not page_errors and not broken, f"Gallery validation failed: {report}"


if __name__ == "__main__":
    main()
