"""Reader preferences in real Chrome; not OS scaling or a WCAG certification."""
import os
import unittest
from playwright.sync_api import sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")


class ReaderPreferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def assert_anchor_landed(self, page, target_id):
        from urllib.parse import unquote, urlsplit
        self.assertEqual(unquote(urlsplit(page.url).fragment), target_id)
        settled = page.evaluate("""async id => {
          await document.fonts.ready;
          const target=document.getElementById(id);
          const header=document.querySelector('.site-header');
          let previous=null,stable=0;
          for(let frame=0;frame<90;frame++){
            await new Promise(resolve=>requestAnimationFrame(resolve));
            const current=[target.getBoundingClientRect().top,header.getBoundingClientRect().bottom,scrollY];
            stable=previous && current.every((value,i)=>Math.abs(value-previous[i])<0.25)?stable+1:0;
            previous=current;
            if(stable>=4)return true;
          }
          return false;
        }""", target_id)
        self.assertTrue(settled, "Anchor position did not settle")
        target = page.locator(f"#{target_id}").bounding_box()
        header = page.locator(".site-header").bounding_box()
        self.assertIsNotNone(target)
        self.assertGreater(target["height"], 0)
        self.assertGreaterEqual(target["y"], header["y"] + header["height"], "Enlarged sticky header obscures the anchor target")
        self.assertLess(target["y"], page.evaluate("innerHeight") - 1, "Anchor destination remains below the viewport")

    def test_anchor_assertion_rejects_an_unscrolled_destination(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 720}, reduced_motion="reduce")
        try:
            page = context.new_page()
            page.goto(BASE + "/research/safety-signals/", wait_until="networkidle")
            # A router can update the fragment while suppressing the actual
            # jump. Exercise that real browser state, not a mocked rectangle.
            page.evaluate("history.replaceState(null, '', '#evidence')")
            self.assertGreater(page.locator("#evidence").bounding_box()["y"], page.evaluate("innerHeight"))
            with self.assertRaises(AssertionError):
                self.assert_anchor_landed(page, "evidence")
        finally:
            context.close()

    def test_browser_default_font_preference_enlarges_copy_and_controls(self):
        # Wide enough to keep the same authored desktop type roles at each
        # preference. Narrow-screen reflow is checked independently.
        cases = [
            ("/about/", ".prose p", 17),
            ("/research/safety-signals/", ".rcase-brief p", 17),
            ("/research/safety-signals/", ".research-explorer .research-choices__options label", 15),
            # Approved composition raises contribution prose to 1rem; scaling stays strict.
            ("/", ".product-index p:not(.product-context)", 16),
            ("/", ".primary-navigation a", 14),
        ]
        for size in [16, 24, 32]:
            with self.subTest(default_font=size):
                context = self.browser.new_context(viewport={"width": 2560, "height": 1200}, reduced_motion="reduce")
                try:
                    page = context.new_page()
                    session = context.new_cdp_session(page)
                    session.send("Page.enable")
                    session.send("Page.setFontSizes", {"fontSizes": {"standard": size, "fixed": size}})
                    for path, selector, reference in cases:
                        page.goto(BASE + path, wait_until="networkidle")
                        page.evaluate("document.fonts.ready")
                        actual = page.locator(selector).first.evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
                        root = page.locator("html").evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
                        self.assertEqual(root, size, "CDP preference calibration")
                        self.assertAlmostEqual(actual, reference * size / 16, places=2, msg=f"{path} {selector} ignores the browser preference")
                finally:
                    context.close()


    def test_enlarged_text_reflows_without_document_scrolling(self):
        import json
        from test_navigation import EXISTING_ROUTES
        failures = []
        observations = []
        for size in [24, 32]:
            for width in [320, 768, 1440]:
                context = self.browser.new_context(viewport={"width": width, "height": 960}, reduced_motion="reduce")
                try:
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    session = context.new_cdp_session(page)
                    session.send("Page.enable")
                    session.send("Page.setFontSizes", {"fontSizes": {"standard": size, "fixed": size}})
                    for path in EXISTING_ROUTES:
                        response = page.goto(BASE + path, wait_until="networkidle")
                        self.assertEqual(response.status, 200, path)
                        page.evaluate("document.fonts.ready")
                        self.assertEqual(page.locator("body").evaluate("e => parseFloat(getComputedStyle(e).fontSize)"), size)
                        overflow = page.evaluate("Math.max(0, document.documentElement.scrollWidth-innerWidth)")
                        observations.append({"path":path,"default_font":size,"width":width,"status":response.status,"overflow":overflow})
                        if overflow > 1:
                            offenders = page.locator("main *, header *, footer *").evaluate_all("""els => els.filter(e=>{const r=e.getBoundingClientRect();return r.width && (r.right>innerWidth+1 || r.left < -1)}).slice(0,8).map(e=>({tag:e.tagName,cls:e.className,text:e.textContent.trim().slice(0,80)}))""")
                            failures.append({"path":path,"default_font":size,"width":width,"overflow":overflow,"offenders":offenders})
                    self.assertEqual(errors, [])
                finally:
                    context.close()
        if os.environ.get("READER_EVIDENCE"):
            from pathlib import Path
            report = Path(os.environ["READER_EVIDENCE"])
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text(json.dumps({"observations":observations,"failures":failures}, indent=2))
        self.assertFalse(failures, json.dumps(failures, indent=2))


    def test_enlarged_text_keeps_anchor_targets_below_sticky_header(self):
        for width in [320, 768, 1024, 1440]:
            with self.subTest(width=width):
                context = self.browser.new_context(viewport={"width": width, "height": 960}, reduced_motion="reduce")
                try:
                    page = context.new_page()
                    session = context.new_cdp_session(page)
                    session.send("Page.enable")
                    session.send("Page.setFontSizes", {"fontSizes": {"standard": 32, "fixed": 32}})
                    page.goto(BASE + "/research/safety-signals/", wait_until="networkidle")
                    page.locator('a[href="#evidence"]').click()
                    self.assert_anchor_landed(page, "evidence")
                finally:
                    context.close()


    def test_skip_link_is_screen_keyboard_navigation_not_print_content(self):
        from playwright.sync_api import expect
        context = self.browser.new_context(reduced_motion="reduce")
        try:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            # Keep a DOM locator: printing intentionally removes this link
            # from the accessibility tree, so a role locator cannot find it.
            skip = page.locator('a.skip-link[href="#main"]')
            self.assertFalse(skip.evaluate("e => e === document.activeElement"))
            page.emulate_media(media="print")
            self.assertEqual(skip.evaluate("e => getComputedStyle(e).display"), "none", "Offscreen fixed link leaks into printed content")
            page.emulate_media(media="screen")
            page.keyboard.press("Tab")
            expect(skip).to_be_focused()
            self.assertGreaterEqual(skip.bounding_box()["y"], 0)
        finally:
            context.close()


    def test_enlarged_text_retains_menu_dialog_and_research_controls(self):
        from playwright.sync_api import expect
        for width in [320, 768, 1024, 1440]:
            with self.subTest(width=width):
                context = self.browser.new_context(viewport={"width": width, "height": 960}, reduced_motion="reduce")
                try:
                    page = context.new_page()
                    session = context.new_cdp_session(page)
                    session.send("Page.enable")
                    session.send("Page.setFontSizes", {"fontSizes": {"standard": 32, "fixed": 32}})
                    page.goto(BASE + "/work/", wait_until="networkidle")
                    menu = page.locator(".menu-toggle")
                    if width == 320:
                        menu.focus()
                        page.keyboard.press("Enter")
                        expect(page.locator("#site-navigation")).to_be_visible()
                        expect(page.get_by_label("Color theme")).to_be_visible()
                        page.keyboard.press("Escape")
                        expect(menu).to_be_focused()
                        expect(page.locator("#site-navigation")).not_to_be_visible()
                    page.get_by_role("link", name="Explore Manulife Advisor AI Underwriting Assistant", exact=True).click()
                    dialog = page.locator("dialog[open]")
                    self.assertTrue(dialog.evaluate("e => e.matches(':modal')"))
                    page.keyboard.press("Escape")
                    expect(dialog).to_have_count(0)
                    page.goto(BASE + "/research/safety-signals/", wait_until="networkidle")
                    page.get_by_role("group", name="Scenario", exact=True).get_by_role("radio", name="Boundary case", exact=True).check()
                    page.get_by_role("group", name="Policy context", exact=True).get_by_role("radio", name="High-stakes assistant", exact=True).check()
                    expect(page.locator("[data-lab-action]")).to_have_text("Safety Escalation")
                    page.get_by_role("button", name="Reset exploration", exact=True).click()
                    expect(page.locator("[data-lab-action]")).to_have_text("Allow")
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                finally:
                    context.close()


    def test_enlarged_menu_labels_do_not_fragment_into_letters(self):
        context = self.browser.new_context(viewport={"width": 320, "height": 960}, reduced_motion="reduce")
        try:
            page = context.new_page()
            session = context.new_cdp_session(page)
            session.send("Page.enable")
            session.send("Page.setFontSizes", {"fontSizes": {"standard": 32, "fixed": 32}})
            page.goto(BASE + "/", wait_until="networkidle")
            page.locator(".menu-toggle").click()
            for selector in [".brand-mark", ".search-utility-label", ".theme-field label"]:
                lines = page.locator(selector).evaluate("e => {const r=document.createRange();r.selectNodeContents(e);return r.getClientRects().length}")
                self.assertEqual(lines, 1, f"{selector} fragments rather than reflowing as a readable label")
            width = page.get_by_label("Color theme").evaluate("""e => {
                const actual=e.getBoundingClientRect().width;
                const previous=e.getAttribute('style');
                e.style.maxWidth='none';
                const intrinsic=e.getBoundingClientRect().width;
                if(previous===null)e.removeAttribute('style');else e.setAttribute('style',previous);
                return {actual,intrinsic};
            }""")
            self.assertGreaterEqual(width["actual"] + 1, width["intrinsic"], "Short native appearance value is unnecessarily clipped")
        finally:
            context.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
