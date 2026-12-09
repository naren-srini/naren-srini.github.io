"""Responsive copy must flow from available width, not editorial <br> tags."""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")

LINE_GEOMETRY = """el => {
  const range = document.createRange();
  range.selectNodeContents(el);
  const rects = [...range.getClientRects()].filter(r => r.width > 0 && r.height > 0);
  return {lines: [...new Set(rects.map(r => Math.round(r.top)))].length,
    width: el.getBoundingClientRect().width,
    font: parseFloat(getComputedStyle(el).fontSize),
    overflowing: rects.some(r => r.left < -1 || r.right > innerWidth + 1)};
}"""

class ResponsiveCopyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_home_statement_uses_one_line_when_width_allows(self):
        with self.browser.new_context(reduced_motion="reduce") as context:
            page = context.new_page()
            for width in [768, 1024, 1440, 1920]:
                with self.subTest(width=width):
                    page.set_viewport_size({"width": width, "height": 1000})
                    page.goto(BASE + "/", wait_until="networkidle")
                    page.evaluate("document.fonts.ready")
                    thesis = page.locator(".product-thesis")
                    expect(thesis).to_have_text("I research, design and build AI products.")
                    result = thesis.evaluate(LINE_GEOMETRY)
                    self.assertEqual(result["lines"], 1, result)
                    self.assertFalse(result["overflowing"], result)

    def test_headings_and_short_table_labels_do_not_force_line_breaks(self):
        routes = ["/", "/about/", "/story/", "/research/safety-signals/"]
        with self.browser.new_context(reduced_motion="reduce") as context:
            page = context.new_page()
            for route in routes:
                with self.subTest(route=route):
                    page.goto(BASE + route, wait_until="networkidle")
                    breaks = page.locator("main h1 br, main h2 br, main h3 br, main .product-thesis br, main .rcase-table thead br")
                    self.assertEqual(breaks.count(), 0, breaks.evaluate_all("els=>els.map(e=>e.parentElement.textContent.trim())"))

    def test_copy_reflows_during_resize_in_both_themes(self):
        for theme in ["light", "dark"]:
            with self.subTest(theme=theme), self.browser.new_context(color_scheme=theme, reduced_motion="reduce") as context:
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(BASE + "/", wait_until="networkidle")
                page.evaluate("document.fonts.ready")
                sizes = []
                for width in [320, 390, 600, 768, 1024, 1440, 1920]:
                    page.set_viewport_size({"width": width, "height": 1000})
                    thesis = page.locator(".product-thesis")
                    geometry = thesis.evaluate(LINE_GEOMETRY)
                    sizes.append(geometry["font"])
                    self.assertGreaterEqual(geometry["font"], 24)
                    self.assertFalse(geometry["overflowing"], (width, geometry))
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
                    self.assertGreaterEqual(geometry["lines"], 1)
                    if width >= 768:
                        self.assertEqual(geometry["lines"], 1, (width, geometry))
                    else:
                        self.assertLessEqual(geometry["lines"], 3, (width, geometry))
                    expect(thesis).to_have_css("white-space", "normal")
                self.assertGreater(sizes[-1], sizes[0], "Typography must respond without reload or JS fitting")
                self.assertEqual(errors, [])

    def test_enlarged_reader_text_and_no_javascript_remain_readable(self):
        for size in [16, 24, 32]:
            with self.subTest(default_font=size), self.browser.new_context(viewport={"width": 320, "height": 960}, reduced_motion="reduce", java_script_enabled=False) as context:
                page = context.new_page()
                session = context.new_cdp_session(page)
                session.send("Page.enable")
                session.send("Page.setFontSizes", {"fontSizes": {"standard": size, "fixed": size}})
                for route in ["/", "/about/", "/research/safety-signals/"]:
                    page.goto(BASE + route, wait_until="networkidle")
                    page.evaluate("document.fonts.ready")
                    self.assertEqual(page.locator("html").evaluate("e=>parseFloat(getComputedStyle(e).fontSize)"), size)
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 321, (size, route))
                    expect(page.locator("main h1")).to_be_visible()
                    if route == "/":
                        expect(page.locator(".product-thesis")).to_have_text("I research, design and build AI products.")

if __name__ == "__main__":
    unittest.main()
