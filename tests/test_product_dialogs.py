"""Product quick views and their progressively enhanced, shareable pages.

Run with the existing frontend-playwright Python; PORTFOLIO_URL selects dev/preview.
"""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4324").rstrip("/")
PRODUCTS = [
    ("advisor-underwriting", "Manulife Advisor AI Underwriting Assistant", "Canada Individual Insurance Underwriting"),
    ("group-benefits", "Group Benefits Knowedgebot", "Canada Group Benefits"),
    ("voice-bot", "VOICE Bot", "Voice of customer"),
]


class ProductDialogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1440, "height": 1000})
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))

    def tearDown(self):
        self.context.close()

    def test_work_is_a_product_index_with_plain_titles_and_engineering_themes(self):
        response = self.page.goto(BASE + "/work/")
        self.assertEqual(response.status, 200)
        expect(self.page.locator("main h1")).to_have_text("Work")
        previews = self.page.locator("[data-product-preview]")
        expect(previews).to_have_count(3)
        for slug, name, context in PRODUCTS:
            preview = previews.filter(has=self.page.get_by_role("heading", name=name, exact=True))
            expect(preview.get_by_role("heading", name=name, exact=True)).to_be_visible()
            expect(preview.locator("h3 a, h3 svg")).to_have_count(0)
            expect(preview).to_contain_text(context)
            expect(preview.get_by_role("link", name="Explore " + name, exact=True)).to_have_attribute("href", f"/work/products/{slug}/")
        expect(self.page.get_by_role('heading', name='Engineering lenses', exact=True)).to_be_visible()
        expect(self.page.locator("a.work-row")).to_have_count(3)
        self.assertEqual(self.errors, [])

    def test_quick_views_open_in_place_with_native_focus_and_close_return(self):
        self.page.goto(BASE + "/work/")
        expect(self.page.locator("dialog[open]")).to_have_count(0)
        for slug, name, business in PRODUCTS:
            with self.subTest(product=slug):
                trigger = self.page.get_by_role("link", name="Explore " + name, exact=True)
                trigger.click()
                dialog = self.page.get_by_role("dialog", name=name, exact=True)
                expect(dialog).to_be_visible()
                self.assertEqual(self.page.url, BASE + "/work/")
                expect(dialog).to_contain_text(business)
                expect(dialog).to_contain_text("What I contributed")
                self.assertTrue(dialog.evaluate("el => el.matches(':modal')"))
                expect(dialog.get_by_role("button", name="Close product details", exact=True)).to_be_focused()
                for _ in range(10):
                    self.page.keyboard.press("Tab")
                    self.assertTrue(dialog.evaluate("el => el.contains(document.activeElement)"))
                # showModal makes the outside document inert without aria-hidden hacks.
                self.page.locator(".wordmark").evaluate("el => el.focus()")
                self.assertTrue(dialog.evaluate("el => el.contains(document.activeElement)"))
                self.page.keyboard.press("Escape")
                expect(dialog).not_to_be_visible()
                expect(trigger).to_be_focused()
                trigger.click()
                dialog.get_by_role("button", name="Close", exact=True).click()
                expect(dialog).not_to_be_visible()
                expect(trigger).to_be_focused()
        self.assertEqual(self.errors, [])

    def test_surface_scroll_lock_and_backdrop_preserve_the_reading_position(self):
        # Concise product records need a shorter real viewport to overflow.
        self.page.set_viewport_size({'width':1440,'height':500})
        self.page.goto(BASE + "/work/")
        trigger = self.page.get_by_role("link", name="Explore Manulife Advisor AI Underwriting Assistant", exact=True)
        self.page.evaluate("window.scrollTo({top: 220, behavior: 'instant'})")
        trigger.scroll_into_view_if_needed()
        before_y = self.page.evaluate("window.scrollY")
        before_top = trigger.bounding_box()["y"]
        trigger.click()
        dialog = self.page.get_by_role("dialog", name=PRODUCTS[0][1], exact=True)
        expect(dialog).to_be_visible()
        surface = dialog.evaluate("el => ({width: el.getBoundingClientRect().width, radius: getComputedStyle(el).borderTopLeftRadius})")
        self.assertLessEqual(surface["width"], 760)
        self.assertEqual(surface["radius"], "24px")
        self.assertAlmostEqual(trigger.bounding_box()["y"], before_top, delta=1)
        self.assertEqual(self.page.locator("html").evaluate("el => getComputedStyle(el).overflowY"), "hidden")
        header = dialog.locator(".product-dialog-header")
        footer = dialog.locator(".product-dialog-footer")
        header_y, footer_y = header.bounding_box()["y"], footer.bounding_box()["y"]
        body = dialog.locator(".product-dialog-body")
        body.evaluate("el => el.scrollTop = el.scrollHeight")
        self.assertGreater(body.evaluate("el => el.scrollTop"), 0)
        self.assertEqual(header.bounding_box()["y"], header_y)
        self.assertEqual(footer.bounding_box()["y"], footer_y)
        # Clicking dialog padding is not a backdrop click.
        box = dialog.bounding_box()
        self.page.mouse.click(box["x"] + 2, box["y"] + box["height"] / 2)
        expect(dialog).to_be_visible()
        self.page.mouse.click(8, 8)
        expect(dialog).not_to_be_visible()
        expect(trigger).to_be_focused()
        expect(self.page.locator("body")).not_to_have_css("position", "fixed")
        self.assertAlmostEqual(self.page.evaluate("window.scrollY"), before_y, delta=1)
        self.assertNotEqual(self.page.locator("html").evaluate("el => getComputedStyle(el).overflowY"), "hidden")
        self.assertEqual(self.errors, [])

    def test_phone_dialogs_fit_both_color_schemes_with_scrollable_content(self):
        for scheme in ["light", "dark"]:
            with self.subTest(scheme=scheme), self.browser.new_context(viewport={"width": 390, "height": 844}, color_scheme=scheme, is_mobile=True, has_touch=True) as context:
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(BASE + "/work/")
                expect(page.locator("html")).to_have_attribute("data-theme", scheme)
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 390)
                for slug, name, business in PRODUCTS:
                    trigger = page.get_by_role("link", name="Explore " + name, exact=True)
                    trigger.click()
                    dialog = page.get_by_role("dialog", name=name, exact=True)
                    expect(dialog).to_be_visible()
                    box = dialog.bounding_box()
                    self.assertGreaterEqual(box["x"], 0)
                    self.assertGreaterEqual(box["y"], 0)
                    self.assertLessEqual(box["x"] + box["width"], 391)
                    self.assertLessEqual(box["y"] + box["height"], 845)
                    self.assertLessEqual(dialog.evaluate("el => el.scrollWidth"), box["width"])
                    page.set_viewport_size({'width':390,'height':500})
                    short_box = dialog.bounding_box()
                    self.assertGreaterEqual(short_box['y'],0)
                    self.assertLessEqual(short_box['y']+short_box['height'],501)
                    body = dialog.locator(".product-dialog-body")
                    body.evaluate("el => el.scrollTop = el.scrollHeight")
                    self.assertGreater(body.evaluate("el => el.scrollTop"), 0)
                    expect(dialog.get_by_role('link', name='Full role responsibilities and context', exact=True)).to_be_in_viewport()
                    expect(dialog.get_by_role("button", name="Close product details", exact=True)).to_be_in_viewport()
                    expect(dialog.get_by_role("button", name="Close", exact=True)).to_be_in_viewport()
                    page.keyboard.press("Escape")
                    expect(dialog).not_to_be_visible()
                    expect(trigger).to_be_focused()
                    page.set_viewport_size({'width':390,'height':844})
                self.assertEqual(errors, [])

    def test_full_page_navigation_cleans_up_the_modal_before_leaving(self):
        self.page.goto(BASE + "/work/")
        self.page.evaluate("""window.addEventListener('pagehide', () => {
          sessionStorage.setItem('product-exit-state', JSON.stringify({
            open: !!document.querySelector('dialog[open]'),
            locked: getComputedStyle(document.body).position === 'fixed'
          }));
        }, {once: true})""")
        self.page.get_by_role("link", name="Explore VOICE Bot", exact=True).click()
        dialog = self.page.get_by_role("dialog", name="VOICE Bot", exact=True)
        dialog.get_by_role("link", name="Open full page", exact=True).click()
        expect(self.page).to_have_url(BASE + "/work/products/voice-bot/")
        expect(self.page.locator("main h1")).to_have_text("VOICE Bot")
        state = self.page.evaluate("JSON.parse(sessionStorage.getItem('product-exit-state'))")
        self.assertEqual(state, {"open": False, "locked": False})
        self.page.go_back()
        expect(self.page.locator("dialog[open]")).to_have_count(0)
        expect(self.page.locator("body")).not_to_have_css("position", "fixed")
        self.assertEqual(self.errors, [])

    def test_modified_and_middle_clicks_keep_the_dedicated_link_behavior(self):
        self.page.goto(BASE + "/work/")
        trigger = self.page.get_by_role("link", name="Explore VOICE Bot", exact=True)
        # Use the platform's native new-tab modifier on both macOS and Linux CI.
        for options in [{"modifiers": ["ControlOrMeta"]}, {"button": "middle"}]:
            with self.context.expect_page() as popup_info:
                trigger.click(**options)
            popup = popup_info.value
            popup.wait_for_load_state()
            expect(popup).to_have_url(BASE + "/work/products/voice-bot/")
            expect(popup.locator("main h1")).to_have_text("VOICE Bot")
            popup.close()
            expect(self.page.locator("dialog[open]")).to_have_count(0)
            self.assertEqual(self.page.url, BASE + "/work/")
        for modifier in ["metaKey", "ctrlKey", "shiftKey", "altKey"]:
            prevented = trigger.evaluate("""(el, modifier) => {
              let intercepted;
              document.addEventListener('click', event => {
                intercepted = event.defaultPrevented;
                event.preventDefault();
              }, {once: true});
              el.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, button: 0, [modifier]: true}));
              return intercepted;
            }""", modifier)
            self.assertFalse(prevented, modifier)
            expect(self.page.locator("dialog[open]")).to_have_count(0)
        self.assertEqual(self.errors, [])

    def test_dedicated_pages_have_all_details_without_javascript(self):
        with self.browser.new_context(java_script_enabled=False) as context:
            page = context.new_page()
            for slug, name, business in PRODUCTS:
                with self.subTest(product=slug):
                    response = page.goto(BASE + f"/work/products/{slug}/")
                    self.assertEqual(response.status, 200)
                    expect(page.locator("main h1")).to_have_text(name)
                    expect(page.locator("main")).to_contain_text(business)
                    for heading in ['Business context', 'What I contributed', 'Scope of this overview']:
                        expect(page.get_by_role("heading", name=heading, exact=True)).to_be_visible()
                    expect(page.get_by_role("heading", name="Delivery", exact=True)).to_have_count(1 if slug == "advisor-underwriting" else 0)
                    expect(page.get_by_role('heading', name='Broader role context', exact=True)).to_have_count(0)
                    expect(page.get_by_role('link', name='Full role responsibilities and context', exact=True)).to_have_attribute('href','/experience/')
                    expect(page.get_by_role('link', name='Professional experience', exact=True)).to_have_attribute('href','https://www.linkedin.com/in/snarayanan-dev/details/experience/')
                    expect(page.locator("main")).not_to_contain_text("20%")
            page.set_default_timeout(5000)
            page.goto(BASE + "/work/")
            expect(page.get_by_role("link", name="Explore VOICE Bot", exact=True)).to_have_count(1)
            page.get_by_role("link", name="Explore VOICE Bot", exact=True).click()
            expect(page.locator("main h1")).to_have_text("VOICE Bot")


if __name__ == "__main__":
    unittest.main(verbosity=2)
