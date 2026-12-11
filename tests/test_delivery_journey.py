"""Continuous delivery reading: native content first, scroll state second."""
import os
import re
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from module_failure import AllModuleFailure

HOME = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4326").rstrip("/")
BASE = HOME + '/about'
SOURCE = (Path(__file__).parents[1] / "src/data/product-practice.ts").read_text().split("export const lifecycle = [", 1)[1]
STAGES = [dict(re.findall(r'(id|title|heading|description|output):\s*"([^"]+)"', record)) for record in SOURCE.split("  {")[1:]]


class DeliveryJourneyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)
        self.errors = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))

    def tearDown(self):
        self.context.close()

    def open_journey(self, page):
        page.goto(BASE + '/', wait_until='networkidle')
        page.locator('details.story-process > summary').click()
        expect(page.locator('details.story-process')).to_have_attribute('open', '')

    def assert_complete_reading(self, page):
        chapters = page.locator("[data-delivery-stage]")
        expect(chapters).to_have_count(7)
        self.assertEqual(len(STAGES), 7)
        self.assertEqual(chapters.evaluate_all("items=>items.map(e=>e.dataset.deliveryStage)"), [s["id"] for s in STAGES])
        for stage, chapter in zip(STAGES, chapters.all()):
            for field in ["heading", "description", "output"]:
                self.assertIn(stage[field], chapter.inner_text())
            self.assertTrue(chapter.evaluate("e=>e.checkVisibility()"))
        expect(page.locator("[data-delivery-journey] [aria-live]")).to_have_count(0)

    def test_about_owns_complete_delivery_and_home_links_to_it(self):
        self.page.goto(HOME, wait_until='networkidle')
        expect(self.page.locator('[data-delivery-journey]')).to_have_count(0)
        expect(self.page.locator('a[href="/about/#practice"]')).to_have_count(1)
        self.page.locator('details.legacy-delivery-links > summary').click()
        expect(self.page.locator('a[href^="/about/#delivery-"]')).to_have_count(7)
        self.open_journey(self.page)
        expect(self.page.get_by_role("heading", name="How I deliver AI products.", exact=True)).to_be_visible()
        expect(self.page.locator('#practice details.story-process [data-delivery-stage]')).to_have_count(7)
        expect(self.page.locator("[data-delivery-journey]").get_by_role("link", name="Explore evaluation work", exact=True)).to_have_attribute("href", "/work/evaluation-observability/")
        self.assert_complete_reading(self.page)
        self.assertEqual(self.errors, [])

    def test_scroll_progresses_and_reverses_without_taking_over_reading(self):
        self.open_journey(self.page)
        root = self.page.locator("[data-delivery-journey]")
        expect(root).to_have_attribute("data-delivery-ready", "true")
        self.page.get_by_role("link", name="Earlier engineering projects", exact=True).evaluate("e=>e.focus({preventScroll:true})")
        history = self.page.evaluate("history.length")
        for stage in STAGES + list(reversed(STAGES[:-1])):
            y = self.page.locator("#delivery-" + stage["id"]).evaluate("""e=>{
                const guide=document.querySelector('[data-delivery-guide]');
                const offset=document.querySelector('.site-header').getBoundingClientRect().height + (matchMedia('(max-width:60rem)').matches?guide.offsetHeight:0) + 32;
                window.scrollTo({top:scrollY+e.getBoundingClientRect().top-offset,behavior:'instant'});
                return scrollY;
            }""")
            expect(root).to_have_attribute("data-current-stage", stage["id"])
            expect(self.page.locator('[data-delivery-link][aria-current="step"]')).to_have_count(1)
            expect(self.page.locator('[data-delivery-link="' + stage["id"] + '"]')).to_have_attribute("aria-current", "step")
            self.page.wait_for_timeout(100)
            self.assertAlmostEqual(self.page.evaluate("scrollY"), y, delta=1)
            self.assertEqual(self.page.evaluate("location.hash"), "")
            self.assertEqual(self.page.evaluate("history.length"), history)
            self.assertEqual(self.page.evaluate("document.activeElement.textContent.trim()"), "Earlier engineering projects")
        self.assertEqual(self.errors, [])

    def test_mobile_guide_follows_only_its_own_scroller_in_both_motion_modes(self):
        for motion in ["no-preference", "reduce"]:
            self.page.emulate_media(reduced_motion=motion)
            self.page.set_viewport_size({"width": 390, "height": 844})
            self.open_journey(self.page)
            root = self.page.locator("[data-delivery-journey]")
            for stage in ["handover", "discover"]:
                y = self.page.locator("#delivery-" + stage).evaluate("""e=>{
                    const g=document.querySelector('[data-delivery-guide]');
                    const h=document.querySelector('.site-header').getBoundingClientRect().height;
                    scrollTo({top:scrollY+e.getBoundingClientRect().top-h-g.offsetHeight-32,behavior:'instant'});
                    return scrollY;
                }""")
                expect(root).to_have_attribute("data-current-stage", stage)
                self.page.wait_for_function("""()=>{
                    const a=document.querySelector('[data-delivery-link][aria-current]')?.getBoundingClientRect();
                    const s=document.querySelector('[data-delivery-scroller]').getBoundingClientRect();
                    return a && a.left>=s.left-1 && a.right<=s.right+1;
                }""")
                self.assertAlmostEqual(self.page.evaluate("scrollY"), y, delta=1)
                self.assertEqual(self.page.evaluate("location.hash"), "")
                if motion == "reduce":
                    self.assertEqual(self.page.locator("[data-delivery-link]").first.evaluate("e=>getComputedStyle(e).transitionDuration"), "0s")
            self.assertEqual(self.errors, [])

    def test_native_anchor_keyboard_and_history_keep_targets_clear(self):
        for width in [390, 1440]:
            self.page.set_viewport_size({"width": width, "height": 1000})
            self.open_journey(self.page)
            link = self.page.get_by_role("navigation", name="Delivery stages").get_by_role("link", name="Validate", exact=True)
            link.focus()
            self.page.keyboard.press("Enter")
            self.page.wait_for_url("**/#delivery-validate")
            expect(link).to_have_attribute("aria-current", "step")
            self.page.wait_for_function("""()=>{
                const target=document.getElementById('delivery-validate').getBoundingClientRect();
                const header=document.querySelector('.site-header').getBoundingClientRect();
                const guide=document.querySelector('[data-delivery-guide]').getBoundingClientRect();
                return target.top>=Math.max(header.bottom,matchMedia('(max-width:60rem)').matches?guide.bottom:0)-1 && target.top<innerHeight;
            }""")
            position = self.page.evaluate("scrollY")
            self.page.go_back()
            self.page.wait_for_url(BASE + "/")
            self.page.go_forward()
            self.page.wait_for_url("**/#delivery-validate")
            self.page.wait_for_function("y=>Math.abs(scrollY-y)<2", arg=position)
        self.assertEqual(self.errors, [])

    def test_all_stages_survive_no_javascript_and_controller_module_failure(self):
        # All-module CSP failure also covers Astro's inlined production controller;
        # aborting only /src/scripts/... tests the dev import graph, not the build.
        for mode in ["no-js", "all-module-failure"]:
            with self.subTest(mode=mode):
                context = self.browser.new_context(java_script_enabled=mode != "no-js", viewport={"width": 390, "height": 844}, reduced_motion="reduce")
                try:
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    failure = AllModuleFailure(page, BASE + "/") if mode == "all-module-failure" else None
                    response = page.goto(BASE + "/", wait_until="networkidle")
                    self.assertEqual(response.status, 200)
                    page.locator('details.story-process > summary').click()
                    expect(page.locator("[data-delivery-ready]")).to_have_count(0)
                    if failure:
                        failure.assert_applied(self)
                    self.assert_complete_reading(page)
                    guide = page.get_by_role("navigation", name="Delivery stages", exact=True)
                    expect(guide.get_by_role("link")).to_have_count(7)
                    self.assertEqual(guide.evaluate("e=>getComputedStyle(e).position"), "static")
                    for stage in STAGES:
                        link = guide.locator('[data-delivery-link="' + stage["id"] + '"]')
                        expect(link).to_have_attribute("href", "#delivery-" + stage["id"])
                        link.click()
                        page.wait_for_url("**/#delivery-" + stage["id"])
                        target = page.locator("#delivery-" + stage["id"])
                        expect(target).to_be_in_viewport()
                        expect(target.get_by_role("heading", name=stage["heading"], exact=True)).to_be_in_viewport()
                        geometry = target.evaluate("""e=>{
                            const header=document.querySelector('.site-header');
                            return {top:e.getBoundingClientRect().top,
                                clearance:getComputedStyle(header).position==='sticky'?header.getBoundingClientRect().bottom:0,
                                viewport:innerHeight};
                        }""")
                        self.assertGreaterEqual(geometry["top"], geometry["clearance"] - 1)
                        self.assertLess(geometry["top"], geometry["viewport"])
                    expect(page.locator("[data-delivery-ready]")).to_have_count(0)
                    self.assertEqual(errors, [])
                finally:
                    context.close()

    def test_scroll_state_does_not_depend_on_observers_or_animation_apis(self):
        self.page.add_init_script("window.IntersectionObserver=undefined;window.ResizeObserver=undefined;Element.prototype.animate=undefined;")
        self.open_journey(self.page)
        self.page.locator("#delivery-ship").evaluate("e=>scrollTo({top:scrollY+e.getBoundingClientRect().top-140,behavior:'instant'})")
        expect(self.page.locator("[data-delivery-journey]")).to_have_attribute("data-current-stage", "ship")
        self.assert_complete_reading(self.page)
        self.assertEqual(self.errors, [])

    def test_real_wheel_input_moves_and_reverses_without_cancellation(self):
        self.open_journey(self.page)
        self.page.locator("#delivery-discover").evaluate("e=>scrollTo({top:scrollY+e.getBoundingClientRect().top-140,behavior:'instant'})")
        self.page.evaluate("window.__wheelCancelled=[];addEventListener('wheel',e=>queueMicrotask(()=>window.__wheelCancelled.push(e.defaultPrevented)),{passive:true})")
        start = self.page.evaluate("scrollY")
        self.page.mouse.move(1100, 700)
        self.page.mouse.wheel(0, 700)
        self.page.wait_for_function("y=>scrollY>y+500", arg=start)
        expect(self.page.locator("[data-delivery-journey]")).not_to_have_attribute("data-current-stage", "discover")
        self.page.mouse.wheel(0, -700)
        expect(self.page.locator("[data-delivery-journey]")).to_have_attribute("data-current-stage", "discover")
        self.page.wait_for_function("y=>Math.abs(scrollY-y)<2", arg=start)
        self.assertEqual(self.page.evaluate("window.__wheelCancelled"), [False, False])

    def test_reflow_and_real_browser_font32_keep_guide_and_reading_separate(self):
        for theme in ["light", "dark"]:
            for font_size in [16, 32]:
                for width in [320, 390, 768, 1440]:
                    with self.subTest(theme=theme, font=font_size, width=width):
                        context = self.browser.new_context(viewport={"width": width, "height": 1000}, color_scheme=theme, reduced_motion="reduce")
                        try:
                            page = context.new_page()
                            session = context.new_cdp_session(page)
                            session.send("Page.enable")
                            session.send("Page.setFontSizes", {"fontSizes": {"standard": font_size, "fixed": font_size}})
                            self.open_journey(page)
                            self.assertEqual(page.locator("html").evaluate("e=>parseFloat(getComputedStyle(e).fontSize)"), font_size)
                            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                            page.locator("#delivery-validate").evaluate("e=>scrollTo({top:scrollY+e.getBoundingClientRect().top-100,behavior:'instant'})")
                            expect(page.locator("[data-delivery-journey]")).to_have_attribute("data-current-stage", "validate")
                            metrics = page.locator("[data-delivery-guide]").evaluate("""g=>{
                                const r=g.getBoundingClientRect(),h=document.querySelector('.site-header').getBoundingClientRect();
                                const c=document.querySelector('#delivery-validate .delivery-chapter__body').getBoundingClientRect();
                                return {top:r.top,headerBottom:h.bottom,right:r.right,width:r.width,contentLeft:c.left,compact:matchMedia('(max-width:60rem)').matches};
                            }""")
                            self.assertGreaterEqual(metrics["top"], metrics["headerBottom"] - 1)
                            if not metrics["compact"]:
                                self.assertLess(metrics["right"], metrics["contentLeft"])
                            self.assert_complete_reading(page)
                        finally:
                            context.close()

    def test_native_stage_jumps_clear_enlarged_masthead_and_guide(self):
        for width in [320, 1440]:
            self.page.set_viewport_size({"width": width, "height": 1000})
            session = self.context.new_cdp_session(self.page)
            session.send("Page.enable")
            session.send("Page.setFontSizes", {"fontSizes": {"standard": 32, "fixed": 32}})
            self.open_journey(self.page)
            self.page.locator('[data-delivery-link="validate"]').focus()
            self.page.keyboard.press("Enter")
            self.page.wait_for_url("**/#delivery-validate")
            expect(self.page.locator('[data-delivery-link="validate"]')).to_have_attribute("aria-current", "step")
            geometry = self.page.locator("#delivery-validate").evaluate("""e=>({
                target:e.getBoundingClientRect().top,
                header:document.querySelector('.site-header').getBoundingClientRect().bottom,
                guide:matchMedia('(max-width:60rem)').matches?document.querySelector('[data-delivery-guide]').getBoundingClientRect().bottom:0
            })""")
            self.assertGreaterEqual(geometry["target"], max(geometry["header"], geometry["guide"]) - 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
