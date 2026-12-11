"""Authored project illustrations retain public context and native navigation.

PORTFOLIO_URL selects the already-running development/production preview.
"""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
PRODUCTS = [
    ("advisor-underwriting", "Manulife Advisor AI Underwriting Assistant",
     "Canada Individual Insurance Underwriting",
     "Built the assistant and handed it over for continued engineering and maintenance.",
     "Built and handed over: a shared foundation for continued engineering",
     "A built assistant, passed on for continued engineering and maintenance."),
    ("group-benefits", "Group Benefits Knowedgebot", "Canada Group Benefits",
     "Built an AI product for the Canada Group Benefits team, applying a research-to-product approach.",
     "Research to product: exploration takes shape in the Group Benefits context",
     "Research-to-product thinking, grounded in Canada Group Benefits."),
    ("voice-bot", "VOICE Bot", "Global Marketing · Voice of customer",
     "Built an AI product for the Voice of customer initiative, connecting a business problem with an engineered solution.",
     "Customer perspectives: the business context for a Global Marketing product",
     "Customer perspectives frame a product for Global Marketing."),
]


class VisualProjectPreviewTests(unittest.TestCase):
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

    def test_three_visual_identities_keep_exact_context_and_accessible_page_fallbacks(self):
        self.page.goto(BASE + "/work/")
        previews = self.page.locator("[data-product-preview]")
        expect(previews).to_have_count(3)
        drawings = []
        for slug, name, business, contribution, image_label, caption in PRODUCTS:
            with self.subTest(product=slug):
                preview = previews.filter(has=self.page.get_by_role("heading", name=name, exact=True))
                expect(preview.locator("h3")).to_have_text(name)
                expect(preview.locator("h3 a")).to_have_count(0)
                expect(preview.locator(".product-context")).to_have_text(business)
                expect(preview).to_contain_text(contribution)
                drawing = preview.get_by_role("img", name=image_label, exact=True)
                expect(drawing).to_be_visible()
                self.assertEqual(drawing.evaluate("el => el.tagName.toLowerCase()"), "svg")
                self.assertGreater(drawing.locator("path, rect, circle, polygon").count(), 5)
                drawings.append(drawing.inner_html())
                expect(preview.locator("figcaption")).to_contain_text("Conceptual illustration")
                expect(preview.locator("figcaption")).to_contain_text(caption)
                trigger = preview.get_by_role("link", name="Explore " + name, exact=True)
                expect(trigger).to_have_attribute("href", f"/work/products/{slug}/")
                response = self.context.request.get(BASE + f"/work/products/{slug}/")
                self.assertEqual(response.status, 200)
                with self.context.new_page() as detail:
                    detail.goto(BASE + f"/work/products/{slug}/")
                    expect(detail.locator("main h1")).to_have_text(name)
                    expect(detail.get_by_role("heading", name="What I contributed", exact=True)).to_be_visible()
        self.assertEqual(len(set(drawings)), 3)
        self.assertEqual(self.errors, [])


    def test_aligned_folio_reflows_in_both_themes_on_home_and_work(self):
        for route in ["/", "/work/"]:
            for width in [390, 768, 1440]:
                for theme in ["light", "dark"]:
                    with self.subTest(route=route, width=width, theme=theme):
                        self.page.set_viewport_size({"width": width, "height": 1000})
                        self.page.emulate_media(color_scheme=theme, reduced_motion="reduce")
                        self.page.goto(BASE + route)
                        theme_control = self.page.get_by_role("switch", name="Dark mode", exact=True)
                        if not theme_control.is_visible():
                            self.page.locator("header").get_by_role("button", name="Menu", exact=True).click()
                        theme_control.set_checked(theme == "dark")
                        expect(self.page.locator("html")).to_have_attribute("data-theme", theme)
                        folio = self.page.locator("[data-product-previews]")
                        expect(folio.locator("[data-product-preview]")).to_have_count(3)
                        geometry = folio.evaluate("""el => {
                          const box = e => {const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}};
                          return {root:box(el), entries:[...el.querySelectorAll('[data-product-preview]')].map(e=>({
                            ...box(e),figure:box(e.querySelector('figure')),copy:box(e.querySelector('.project-copy')),
                            display:getComputedStyle(e).display,
                            text:[...e.querySelectorAll('h3,p,figcaption,a')].map(t=>({...box(t),size:parseFloat(getComputedStyle(t).fontSize)}))
                          }))};
                        }""")
                        first, second, third = geometry["entries"]
                        self.assertGreater(first["w"], geometry["root"]["w"] * .95)
                        if width >= 700:
                            self.assertAlmostEqual(second["w"], third["w"], delta=1)
                            self.assertAlmostEqual(second["y"], third["y"], delta=1)
                            self.assertAlmostEqual(second["figure"]["y"], third["figure"]["y"], delta=1)
                            self.assertAlmostEqual(second["copy"]["y"], third["copy"]["y"], delta=1)
                            self.assertGreater(third["x"], second["x"] + second["w"])
                        else:
                            self.assertGreater(second["y"], first["bottom"])
                            self.assertGreater(third["y"], second["bottom"])
                        if width == 1440:
                            self.assertEqual(first["display"], "grid")
                            self.assertGreater(first["copy"]["x"], first["figure"]["right"])
                        else:
                            self.assertGreater(first["copy"]["y"], first["figure"]["bottom"])
                        for entry in geometry["entries"]:
                            self.assertGreater(entry["figure"]["h"], 170)
                            for text in entry["text"]:
                                self.assertGreaterEqual(text["x"], entry["x"] - 1)
                                self.assertLessEqual(text["right"], entry["right"] + 1)
                                self.assertGreaterEqual(text["size"], 14)
                        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), width)
        self.assertEqual(self.errors, [])


    def test_illustrated_entries_keep_keyboard_modals_and_full_page_exit(self):
        self.page.emulate_media(reduced_motion="reduce")
        for route in ["/", "/work/"]:
            self.page.goto(BASE + route)
            for slug, name, business, *_ in PRODUCTS:
                with self.subTest(route=route, product=slug):
                    trigger = self.page.get_by_role("link", name="Explore " + name, exact=True)
                    trigger.focus()
                    # Arrive with a real Tab so the shared :focus-visible contract is exercised.
                    self.page.keyboard.press("Shift+Tab")
                    self.page.keyboard.press("Tab")
                    expect(trigger).to_be_focused()
                    self.assertTrue(trigger.evaluate("el=>el.matches(':focus-visible')"))
                    self.assertEqual(trigger.evaluate("el=>getComputedStyle(el).outlineStyle"), "solid")
                    self.page.keyboard.press("Enter")
                    dialog = self.page.get_by_role("dialog", name=name, exact=True)
                    expect(dialog).to_be_visible()
                    self.assertTrue(dialog.evaluate("el=>el.matches(':modal')"))
                    self.assertEqual(self.page.url, BASE + route)
                    expect(dialog).to_contain_text(business)
                    for _ in range(8):
                        self.page.keyboard.press("Tab")
                        self.assertTrue(dialog.evaluate("el=>el.contains(document.activeElement)"))
                    self.page.keyboard.press("Escape")
                    expect(dialog).not_to_be_visible()
                    expect(trigger).to_be_focused()
                    expect(self.page.locator("body")).not_to_have_css("position", "fixed")
                    trigger.press("Enter")
                    dialog.get_by_role("link", name="Open full page", exact=True).click()
                    expect(self.page).to_have_url(BASE + f"/work/products/{slug}/")
                    expect(self.page.locator("main h1")).to_have_text(name)
                    self.page.goto(BASE + route)
            self.assertEqual(self.page.locator(".project-art").evaluate_all(
                "els=>els.flatMap(el=>el.getAnimations({subtree:true})).length"), 0)
        self.assertEqual(self.errors, [])

    def test_no_javascript_keeps_all_drawings_and_native_explore_navigation(self):
        for width in [390, 768, 1440]:
            for theme in ["light", "dark"]:
                with self.subTest(width=width, theme=theme), self.browser.new_context(
                    java_script_enabled=False, viewport={"width": width, "height": 1000},
                    color_scheme=theme, reduced_motion="reduce",
                ) as context:
                    page = context.new_page()
                    for route in ["/", "/work/"]:
                        page.goto(BASE + route)
                        expect(page.locator("[data-product-preview]")).to_have_count(3)
                        for slug, name, business, contribution, image_label, caption in PRODUCTS:
                            expect(page.get_by_role("img", name=image_label, exact=True)).to_be_visible()
                            expect(page.locator("[data-product-preview]").filter(has=page.get_by_role(
                                "heading", name=name, exact=True))).to_contain_text(contribution)
                            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
                            page.get_by_role("link", name="Explore " + name, exact=True).click()
                            expect(page).to_have_url(BASE + f"/work/products/{slug}/")
                            expect(page.locator("main h1")).to_have_text(name)
                            expect(page.get_by_role("heading", name="What I contributed", exact=True)).to_be_visible()
                            expect(page.get_by_role("heading", name="Scope of this overview", exact=True)).to_be_visible()
                            page.goto(BASE + route)


if __name__ == "__main__":
    unittest.main(verbosity=2)
