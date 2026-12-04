"""Real-Chrome regression for Escape priority between the menu and native modal.

Run with ~/.hermes/tools/frontend-playwright/bin/python; PORTFOLIO_URL selects
an existing server (defaults to the production preview on port 4325).
"""
import os
import unittest

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
PRODUCT = "Manulife Advisor AI Underwriting Assistant"


class OverlayPriorityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 390, "height": 844})
        self.page = self.context.new_page()
        self.page.set_default_timeout(4000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))

    def tearDown(self):
        self.context.close()

    def open_menu(self, path):
        response = self.page.goto(BASE + path)
        self.assertEqual(response.status, 200)
        menu = self.page.locator(".site-header").get_by_role("button", name="Menu", exact=True)
        menu.focus()
        self.page.keyboard.press("Enter")
        expect(menu).to_have_attribute("aria-expanded", "true")
        expect(self.page.locator("#site-navigation")).to_be_visible()
        return menu

    def test_native_modal_gets_first_escape_before_background_menu(self):
        for path in ["/", "/work/"]:
            with self.subTest(path=path):
                menu = self.open_menu(path)
                trigger = self.page.get_by_role("link", name="Explore " + PRODUCT, exact=True)
                # Tab out of the non-modal disclosure instead of clicking outside it.
                for _ in range(60):
                    self.page.keyboard.press("Tab")
                    if trigger.evaluate("el => el === document.activeElement"):
                        break
                expect(trigger).to_be_focused()
                expect(menu).to_have_attribute("aria-expanded", "true")
                self.page.keyboard.press("Enter")
                # Keep the DOM locator usable after the native dialog closes
                # and is removed from the accessibility tree.
                dialog = self.page.locator("#" + trigger.get_attribute("data-product-open"))
                expect(self.page.get_by_role("dialog", name=PRODUCT, exact=True)).to_be_visible()
                self.assertTrue(dialog.evaluate("el => el.matches(':modal')"))
                expect(dialog.get_by_role("button", name="Close product details", exact=True)).to_be_focused()
                expect(menu).to_have_attribute("aria-expanded", "true")
                dialog.evaluate("""el => {
                    el.overlayCancelEvents = [];
                    el.addEventListener('cancel', event => {
                        el.overlayCancelEvents.push({
                            trusted: event.isTrusted,
                            prevented: event.defaultPrevented
                        });
                    });
                }""")

                self.page.keyboard.press("Escape")
                expect(dialog).not_to_be_visible()
                expect(trigger).to_be_focused()
                expect(menu).to_have_attribute("aria-expanded", "true")
                self.assertEqual(dialog.evaluate("el => el.overlayCancelEvents"), [
                    {"trusted": True, "prevented": False}
                ])
                expect(self.page.locator("body")).not_to_have_css("position", "fixed")
                self.assertEqual(self.page.url, BASE + path)

                self.page.keyboard.press("Escape")
                expect(menu).to_have_attribute("aria-expanded", "false")
                expect(self.page.locator("#site-navigation")).not_to_be_visible()
                expect(menu).to_be_focused()
                expect(dialog).not_to_be_visible()
        self.assertEqual(self.errors, [])

    def test_menu_only_escape_still_closes_disclosure_and_returns_focus(self):
        for path in ["/", "/work/"]:
            with self.subTest(path=path):
                menu = self.open_menu(path)
                self.page.keyboard.press("Tab")
                expect(self.page.locator("#primary-navigation a").first).to_be_focused()
                self.page.keyboard.press("Escape")
                expect(menu).to_have_attribute("aria-expanded", "false")
                expect(self.page.locator("#site-navigation")).not_to_be_visible()
                expect(menu).to_be_focused()
        self.assertEqual(self.errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
