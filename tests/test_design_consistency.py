"""Semantic visual-role consistency across actual portfolio pages."""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")


def control_style(locator):
    return locator.evaluate("""e=>{
        const s=getComputedStyle(e);
        return {family:s.fontFamily,size:parseFloat(s.fontSize),weight:s.fontWeight,leading:parseFloat(s.lineHeight),radius:parseFloat(s.borderTopLeftRadius),minimum:parseFloat(s.minHeight),decoration:s.textDecorationLine,color:s.color};
    }""")


class DesignConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_primary_actions_share_the_same_visual_role(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light", reduced_motion="reduce") as context:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            root_size = page.locator("html").evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")
            primary = page.locator(".intro-actions .button.primary")
            expect(primary).to_have_count(1)
            observed = {"home primary": control_style(primary)}
            triggers = page.locator("[data-product-open]")
            expect(triggers).to_have_count(3)
            triggers.first.click()
            dialog = page.get_by_role("dialog")
            expect(dialog).to_be_visible()
            done = dialog.get_by_role("button", name="Close", exact=True)
            expect(done).to_have_count(1)
            observed["modal primary"] = control_style(done)
            page.keyboard.press("Escape")
            expect(dialog).not_to_be_visible()
            page.goto(BASE + "/search/", wait_until="networkidle")
            submit = page.get_by_role("button", name="Search", exact=True)
            expect(submit).to_have_count(1)
            observed["search primary"] = control_style(submit)
            for name, style in observed.items():
                with self.subTest(role=name):
                    self.assertIn("Figtree", style["family"])
                    self.assertAlmostEqual(style["size"], root_size * .9375, delta=.05, msg=str(style))
                    self.assertEqual(style["weight"], "550", str(style))
                    self.assertAlmostEqual(style["leading"], style["size"] * 1.45, delta=.1, msg=str(style))
                    self.assertEqual(style["radius"], 6, str(style))
                    self.assertEqual(style["minimum"], 48, str(style))

    def test_standalone_secondary_actions_share_a_readable_role(self):
        plan = [
            ("/", ".intro-actions .text-action", 2),
            ("/", ".project-folio .product-read", 3),
            ("/story/", ".story-action", 2),
            ("/research/safety-signals/", ".rcase-link", 2),
            *[("/work/products/" + slug + "/", ".product-detail-back a", 1)
              for slug in ("advisor-underwriting", "group-benefits", "voice-bot")],
        ]
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce") as context:
            page = context.new_page()
            for route, selector, count in plan:
                page.goto(BASE + route, wait_until="networkidle")
                root = page.locator("html").evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")
                ink = page.locator("body").evaluate("e=>getComputedStyle(e).color")
                actions = page.locator(selector)
                expect(actions).to_have_count(count)
                for index, action in enumerate(actions.all()):
                    with self.subTest(route=route, selector=selector, index=index):
                        style = control_style(action)
                        self.assertAlmostEqual(style["size"], root * .9375, delta=.05, msg=str(style))
                        self.assertEqual(style["weight"], "550", str(style))
                        self.assertAlmostEqual(style["leading"], style["size"] * 1.45, delta=.1, msg=str(style))
                        self.assertGreaterEqual(style["minimum"], 44)
                        self.assertIn("underline", style["decoration"])
                        self.assertEqual(style["color"], ink)

    def test_phone_action_does_not_shrink_the_shared_label_role(self):
        with self.browser.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce") as context:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            action = page.locator(".intro-actions .text-action")
            expect(action).to_have_count(2)
            root = page.locator("html").evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")
            for link in action.all():
                self.assertAlmostEqual(control_style(link)["size"], root * .9375, delta=.05)

    def test_primary_submit_animates_its_actual_hover_feedback(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference") as context:
            page = context.new_page()
            page.goto(BASE + "/search/", wait_until="networkidle")
            button = page.get_by_role("button", name="Search", exact=True)
            expect(button).to_have_count(1)
            before = button.evaluate("e=>getComputedStyle(e).filter")
            button.hover()
            expect(button).not_to_have_css("filter", before)
            duration = button.evaluate("""e=>{
                const s=getComputedStyle(e), p=s.transitionProperty.split(',').map(x=>x.trim());
                const d=s.transitionDuration.split(',').map(x=>x.trim()).map(x=>parseFloat(x)/(x.endsWith('ms')?1000:1));
                const index=p.findLastIndex(x=>x==='filter'||x==='all');
                return index<0?0:d[index%d.length];
            }""")
            self.assertGreater(duration, 0, "The changing filter needs its own transition, not an unrelated border transition")
            self.assertLessEqual(duration, .25)


if __name__ == "__main__":
    unittest.main(verbosity=2)
