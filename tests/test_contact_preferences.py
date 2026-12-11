"""Connect's scoped type must not override browser reading preferences."""
import os
import unittest
from playwright.sync_api import sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")


class ContactPreferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def assert_contact_actions_readable(self, page):
        actions = page.locator(".contact-channel .profile-link").all()
        self.assertEqual(len(actions), 2, "Expected both professional-profile and GitHub actions")
        self.assertEqual([action.get_attribute("href") for action in actions], [
            "https://www.linkedin.com/in/snarayanan-dev/",
            "https://github.com/naren-srini",
        ])
        for action in actions:
            metrics = action.evaluate("e => ({height:e.getBoundingClientRect().height,line:parseFloat(getComputedStyle(e).lineHeight),text:e.textContent.trim()})")
            self.assertLessEqual(metrics["height"], max(48, metrics["line"] + 10) + 1, metrics)

    def test_readability_assertion_rejects_missing_contact_actions(self):
        context = self.browser.new_context(reduced_motion="reduce")
        try:
            page = context.new_page()
            page.goto(BASE + "/connect/", wait_until="networkidle")
            page.locator(".contact-channel .profile-link").evaluate_all("els=>els.forEach(el=>el.remove())")
            with self.assertRaises(AssertionError):
                self.assert_contact_actions_readable(page)
        finally:
            context.close()

    def test_scoped_contact_type_respects_browser_defaults(self):
        for size in [16, 24, 32]:
            with self.subTest(default_font=size):
                context = self.browser.new_context(viewport={"width": 1440, "height": 960}, reduced_motion="reduce")
                try:
                    page = context.new_page()
                    session = context.new_cdp_session(page)
                    session.send("Page.enable")
                    session.send("Page.setFontSizes", {"fontSizes": {"standard": size, "fixed": size}})
                    page.goto(BASE + "/connect/", wait_until="networkidle")
                    self.assertEqual(page.locator("html").evaluate("e => parseFloat(getComputedStyle(e).fontSize)"), size)
                    for selector, reference in [(".contact-channel .profile-link", 24), (".channel-copy span", 14)]:
                        actual = page.locator(selector).first.evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
                        self.assertAlmostEqual(actual, reference * size / 16, places=2, msg=selector)
                finally:
                    context.close()


    def test_enlarged_contact_actions_keep_their_short_names_readable(self):
        for width in [320, 768]:
            with self.subTest(width=width):
                context = self.browser.new_context(viewport={"width": width, "height": 960}, reduced_motion="reduce")
                try:
                    page = context.new_page()
                    session = context.new_cdp_session(page)
                    session.send("Page.enable")
                    session.send("Page.setFontSizes", {"fontSizes": {"standard": 32, "fixed": 32}})
                    page.goto(BASE + "/connect/", wait_until="networkidle")
                    page.evaluate("document.fonts.ready")
                    self.assert_contact_actions_readable(page)
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                finally:
                    context.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
