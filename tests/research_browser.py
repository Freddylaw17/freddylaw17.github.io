"""Run from the homepage repo root with Python Playwright and Chromium installed."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check(browser, origin, width, height):
    context = browser.new_context(viewport={"width": width, "height": height},
                                  color_scheme="dark" if width < 600 else "light")
    context.grant_permissions(["clipboard-read", "clipboard-write"], origin=origin)
    context.route("**/*", lambda r: r.continue_() if r.request.url.startswith(origin + "/")
                  else r.abort())
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin + "/")
    page.locator('a[href="/research/"]:visible').first.click()  # header nav and the page body both link here
    expect(page.locator("main h1")).to_contain_text("Data & citations")
    for city in ("london", "hk", "nyc", "shenzhen"):
        page.locator(f'nav a[href="#{city}"]').click()
        area = page.locator("#" + city)
        expect(area).to_be_visible()
        if city in ("london", "hk"):
            area.locator("summary").click()
            with page.expect_download() as event:
                area.locator("a[download]").click()
            download = event.value
            name = download.suggested_filename
            assert name.startswith("ChurchMaps-" + city + "-")
            assert download.path().read_bytes() == (ROOT / "research" / name).read_bytes()
        for button in area.locator("[data-copy]").all():
            button.click()
            expect(button.locator("..").locator('[role="status"]')).to_contain_text("Copied")
            value = page.locator("#" + button.get_attribute("data-copy")).text_content()
            assert page.evaluate("navigator.clipboard.readText()") == value
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: undefined})")
    page.locator('button[data-copy="cite-hk"]').click()
    assert page.evaluate("getSelection().toString()") == page.locator("#cite-hk").text_content()

    for city, selector, view in [
        ("nyc", ".action", "#view-table"),
        ("nyc", ".links a:first-child", "#view-about"),
        ("shenzhen", ".links a:first-child", "#v-method"),
    ]:
        page.goto(origin + "/research/#" + city)
        link = page.locator(f"#{city} {selector}")
        assert urlsplit(link.get_attribute("href")).fragment
        link.click()
        expect(page.locator(view)).to_be_visible(timeout=15000)
        if view != "#view-table":
            expect(page.locator(f'{view} a[href="https://churchmaps.org/research/#{city}"]')).to_be_visible()
    assert not errors, errors
    print(f"Passed at {width} x {height}")
    context.close()


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch()
        try:
            for size in ((390, 844), (1366, 900)):
                check(browser, f"http://127.0.0.1:{server.server_port}", *size)
        finally:
            browser.close()
            server.shutdown()
