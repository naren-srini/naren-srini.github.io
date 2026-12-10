"""The primary homepage action remains inside the opening phone viewport."""
import os
import unittest
from playwright.sync_api import sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")


class HomeCTAViewportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def assert_opening_work_action(self, width, theme):
        context = self.browser.new_context(
            viewport={"width": width, "height": 844},
            color_scheme=theme,
            reduced_motion="reduce",
        )
        try:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="load")
            page.evaluate("document.fonts.ready")
            self.assertEqual(page.evaluate("window.scrollY"), 0)
            primary = page.locator(".intro-actions a.button.primary[href='/work/']")
            self.assertEqual(primary.count(), 1)
            bounds = primary.bounding_box()
            self.assertIsNotNone(bounds)
            self.assertGreaterEqual(bounds["y"], 0, bounds)
            self.assertLessEqual(bounds["y"] + bounds["height"], 844,
                                 f"{width}px {theme}: Work CTA outside opening viewport: {bounds}")
        finally:
            context.close()

    def test_375_light(self):
        self.assert_opening_work_action(375, "light")

    def test_375_dark(self):
        self.assert_opening_work_action(375, "dark")

    def test_390_light(self):
        self.assert_opening_work_action(390, "light")

    def test_390_dark(self):
        self.assert_opening_work_action(390, "dark")


if __name__ == "__main__":
    unittest.main(verbosity=2)
