"""Capture documentation screenshots with Playwright.

Starts the Flask app in-process via Werkzeug's simple server on a background
thread, drives a headless Chromium through the login + key views, and writes
PNGs into docs/screenshots/. Run with:

    python scripts/capture_screenshots.py

This is a developer/CI utility, not part of the runtime app.
"""

from __future__ import annotations

import sys
import threading
import time
from pathlib import Path
from wsgiref.simple_server import make_server

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402

from marketing_sales_system.config import get_config  # noqa: E402
from marketing_sales_system.web import create_app  # noqa: E402

OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
PORT = 5057
BASE = f"http://127.0.0.1:{PORT}"


def serve():
    app = create_app(get_config())
    server = make_server("127.0.0.1", PORT, app)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    time.sleep(1.0)
    return server


def login(page):
    page.goto(f"{BASE}/login", wait_until="networkidle")
    page.fill("#username", "admin")
    page.fill("#password", "admin123")
    page.click('.auth-form button[type="submit"]')
    page.wait_for_url(f"{BASE}/", wait_until="networkidle")
    page.wait_for_selector(".stat-card", timeout=5000)
    page.wait_for_timeout(600)


def shot(page, name):
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / name))
    print(f"  saved {name}")


def main():
    serve()
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # --- Desktop light: login ---
        ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=2)
        page = ctx.new_page()
        page.goto(f"{BASE}/login", wait_until="networkidle")
        page.wait_for_timeout(500)
        shot(page, "login.png")

        # --- Desktop light: overview ---
        login(page)
        shot(page, "dashboard-overview.png")

        # --- Desktop light: a data table (products) ---
        page.click('.nav-link[data-view="products"]')
        page.wait_for_selector('[data-table="products"] tbody tr', timeout=5000)
        shot(page, "products.png")

        # --- Desktop light: modal form (opened from the visible products panel) ---
        page.click('[data-panel="products"] [data-add="products"]')
        page.wait_for_selector("#modal-backdrop:not(.is-hidden)")
        page.wait_for_timeout(300)
        shot(page, "add-form.png")
        ctx.close()

        # --- Desktop DARK: overview ---
        ctx = browser.new_context(
            viewport={"width": 1280, "height": 800},
            device_scale_factor=2,
            color_scheme="dark",
        )
        page = ctx.new_page()
        login(page)
        page.evaluate("document.documentElement.setAttribute('data-theme','dark')")
        page.wait_for_timeout(400)
        shot(page, "dashboard-dark.png")
        ctx.close()

        # --- Mobile light: overview ---
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = ctx.new_page()
        login(page)
        shot(page, "mobile-overview.png")
        ctx.close()

        browser.close()
    print("All screenshots captured.")


if __name__ == "__main__":
    main()
