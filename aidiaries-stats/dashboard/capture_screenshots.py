#!/usr/bin/env python3
"""
capture_screenshots.py — Repeatable headless verification + screenshot capture for dashboard/index.html.

Serves dashboard/ locally via Python http.server, renders index.html against BOTH:
  1. Real `aidiaries-stats/stats.json` (phone 390x844 top + full, desktop 1440x900)
  2. Doctored `dashboard/stats-doctored.json` (phone 390x844, desktop 1440x900)
  3. HTTP 500 error-state check
Verifies zero external requests, zero console errors, zero horizontal overflow at 390px,
above-the-fold glance layer visibility, zero github.io links, and zero Golden Hour Instagram rows.
"""

from __future__ import annotations

import functools
import http.server
import json
import socketserver
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DASH_DIR = Path(__file__).resolve().parent
REAL_STATS = DASH_DIR.parent / "stats.json"
DOCTORED_STATS = DASH_DIR / "stats-doctored.json"


def start_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def run_suite() -> dict:
    httpd, port = start_server(DASH_DIR)
    base_url = f"http://127.0.0.1:{port}/index.html"
    report: dict = {"checks": {}, "screenshots": []}

    real_body = REAL_STATS.read_text(encoding="utf-8")
    doc_body = DOCTORED_STATS.read_text(encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_PATH, headless=True)

        def capture_case(name: str, stats_body: str, width: int, height: int, full_page: bool, out_name: str, check_fold: bool = False):
            ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=2)
            page = ctx.new_page()
            console_errors = []
            external_requests = []
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: console_errors.append(str(e)))
            page.on("request", lambda r: external_requests.append(r.url) if not r.url.startswith(f"http://127.0.0.1:{port}/") else None)

            page.route(
                f"http://127.0.0.1:{port}/stats.json",
                lambda route: route.fulfill(status=200, content_type="application/json", body=stats_body),
            )
            page.goto(base_url, wait_until="networkidle")
            page.wait_for_selector(".change-grid")

            metrics = page.evaluate("""() => {
                const sw = document.documentElement.scrollWidth;
                const iw = window.innerWidth;
                const cg = document.querySelector('.change-grid')?.getBoundingClientRect();
                const ts = document.querySelector('.totals-strip')?.getBoundingClientRect();
                const ghCard = document.querySelector('.ch-card.gh');
                const ghHasIG = ghCard ? /instagram/i.test(Array.from(ghCard.querySelectorAll('.surf-row')).map(e => e.textContent).join(' ')) : false;
                const links = Array.from(document.querySelectorAll('a[href]')).map(a => a.getAttribute('href'));
                const hasGithubIo = links.some(h => /github\\.io/i.test(h || ''));
                const buttons = Array.from(document.querySelectorAll('button, .btn, .fbtn, .surf-link'));
                const minTapH = Math.min(...buttons.map(b => Math.round(b.getBoundingClientRect().height)));
                const zeroPills = document.querySelectorAll('.vm-cell.is-zero').length;
                const unkPills = document.querySelectorAll('.vm-cell.is-unk').length;
                const brkPills = document.querySelectorAll('.vid-row.is-breakout').length;
                const staleBanner = Boolean(document.querySelector('.banner.stale'));
                return {
                    scrollWidth: sw,
                    innerWidth: iw,
                    noHorizontalOverflow: sw <= iw,
                    changeBottomPx: cg ? Math.round(cg.bottom) : null,
                    totalsBottomPx: ts ? Math.round(ts.bottom) : null,
                    aboveFold844: ts ? ts.bottom <= 844 : false,
                    ghHasIG,
                    hasGithubIo,
                    minTapHeightPx: minTapH,
                    zeroPills,
                    unkPills,
                    brkPills,
                    staleBanner,
                };
            }""")

            out_path = DASH_DIR / out_name
            page.screenshot(path=str(out_path), full_page=full_page)
            report["screenshots"].append(out_name)
            report["checks"][name] = {
                "console_errors": console_errors,
                "external_requests": external_requests,
                **metrics,
            }
            ctx.close()

        # 1. Real stats.json captures
        capture_case("real_phone_fold", real_body, 390, 844, False, "screenshot-real-phone-top.png", check_fold=True)
        capture_case("real_phone_full", real_body, 390, 844, True, "screenshot-real-phone-full.png")
        capture_case("real_desktop", real_body, 1440, 900, True, "screenshot-real-desktop.png")

        # 2. Doctored fixture captures
        capture_case("doctored_phone", doc_body, 390, 844, True, "screenshot-doctored-phone.png")
        capture_case("doctored_desktop", doc_body, 1440, 900, True, "screenshot-doctored-desktop.png")

        # 3. Loud HTTP 500 error-state check
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.route(
            f"http://127.0.0.1:{port}/stats.json",
            lambda route: route.fulfill(status=500, content_type="text/plain", body="Internal Error"),
        )
        page.goto(base_url, wait_until="networkidle")
        err_txt = page.locator(".banner.error").text_content()
        report["checks"]["http_500_error_state"] = {"rendered_loud_error": "FAILED TO LOAD" in (err_txt or ""), "text": (err_txt or "").strip()}
        ctx.close()

        browser.close()

    httpd.shutdown()
    return report


if __name__ == "__main__":
    res = run_suite()
    print(json.dumps(res, indent=2))
