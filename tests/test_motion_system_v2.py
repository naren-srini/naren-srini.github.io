"""Behavioral motion contracts for the built portfolio, not CSS declarations alone."""
import os
import unittest
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")

NAV_PROBE = """window.__readingNavigation={seen:false,finished:false,animations:[]};
addEventListener('pagereveal',event=>{
 const state=window.__readingNavigation={seen:!!event.viewTransition,finished:false,animations:[]};
 if(!event.viewTransition){state.finished=true;return;}
 event.viewTransition.ready.then(()=>{state.animations=document.getAnimations().map(a=>({
  pseudo:a.effect?.pseudoElement,frames:a.effect?.getKeyframes(),duration:a.effect?.getComputedTiming().duration
 }));},error=>state.error=String(error));
 event.viewTransition.finished.then(()=>state.finished=true);
});"""


class MotionSystemV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_current_section_rule_survives_forced_colors(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, forced_colors="active")
        try:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            self.assertTrue(page.evaluate("matchMedia('(forced-colors: active)').matches"))
            marker = page.locator("header .current-section-indicator")
            self.assertEqual(marker.count(), 1)
            state = marker.evaluate("""e => {const s=getComputedStyle(e);return {
              border:s.borderBottomStyle,width:parseFloat(s.borderBottomWidth),
              color:s.borderBottomColor,ground:getComputedStyle(e.closest('header')).backgroundColor,
              height:e.getBoundingClientRect().height};}""")
            self.assertEqual(state["border"], "solid", state)
            self.assertGreaterEqual(state["width"], 1, state)
            self.assertNotEqual(state["color"], state["ground"], state)
            self.assertLessEqual(state["height"], 3, state)
        finally:
            context.close()

    def test_native_navigation_carries_only_the_current_section_rule_across_the_masthead(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference")
        try:
            page = context.new_page()
            page.add_init_script(NAV_PROBE)
            page.goto(BASE + "/", wait_until="networkidle")
            marker = page.locator("header .current-section-indicator")
            self.assertEqual(marker.count(), 1, "A bounded section rule should connect navigation states")
            before_header = page.locator(".site-header").bounding_box()
            page.locator('header nav a[href="/work/"]').click()
            page.wait_for_url("**/work/")
            page.wait_for_function("window.__readingNavigation.finished")
            state = page.evaluate("window.__readingNavigation")
            self.assertTrue(state["seen"])
            self.assertNotIn("error", state)
            groups = [animation for animation in state["animations"] if animation.get("pseudo") == "::view-transition-group(portfolio-current-section)"]
            self.assertEqual(len(groups), 1, state)
            positions = {frame["transform"] for frame in groups[0]["frames"] if "transform" in frame}
            self.assertGreater(len(positions), 1, "The active rule must actually connect the old and new section positions")
            after_header = page.locator(".site-header").bounding_box()
            for key in ["x", "y", "width", "height"]:
                self.assertAlmostEqual(before_header[key], after_header[key], delta=0.25)
            rect = marker.bounding_box()
            self.assertLessEqual(rect["height"], 3)
            self.assertLessEqual(rect["width"], 140)
            self.assertGreaterEqual(rect["y"], after_header["y"])
            self.assertLessEqual(rect["y"] + rect["height"], after_header["y"] + after_header["height"])
        finally:
            context.close()

    def test_navigation_intent_prefetch_preserves_real_document_navigation(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 1000})
        try:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            link = page.locator('header nav a[href="/work/"]')
            self.assertEqual(link.count(), 1)
            page.evaluate("window.__motionOriginalDocument=true")
            try:
                with page.expect_request(lambda request: request.url.rstrip('/') == (BASE + '/work/').rstrip('/'), timeout=2500) as pending:
                    link.hover()
                request = pending.value
            except PlaywrightTimeoutError:
                self.fail("A deliberate primary-navigation hover did not prefetch its same-site destination")
            self.assertFalse(request.is_navigation_request(), "Intent must not navigate before activation")
            self.assertEqual(page.url.rstrip('/'), BASE)
            link.click()
            page.wait_for_url("**/work/")
            self.assertTrue(page.evaluate("window.__motionOriginalDocument === undefined"), "Prefetch must not replace native documents with a client router")
        finally:
            context.close()

    def test_role_disclosure_interpolates_real_geometry_without_delaying_open_state(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference")
        try:
            page = context.new_page()
            page.goto(BASE + "/experience/", wait_until="networkidle")
            target = page.locator(".entry-details:not([open])").first
            self.assertEqual(target.count(), 1)
            target.scroll_into_view_if_needed()
            result = target.evaluate("""async element => {
              const before=element.getBoundingClientRect().height;
              element.querySelector('summary').click();
              const opened=element.open, frames=[], start=performance.now();
              // Chromium's native details pseudo can animate without exposing
              // its transition through Element.getAnimations(). Measure the
              // rendered geometry in the visible document instead.
              await new Promise(resolve=>{function sample(now){
                frames.push(element.getBoundingClientRect().height);
                if(now-start<360)requestAnimationFrame(sample);else resolve();
              }requestAnimationFrame(sample)});
              const after=element.getBoundingClientRect().height;
              return {before,after,opened,frames,
                intermediate:frames.filter(height=>height>before+1&&height<after-1).length};
            }""")
            self.assertTrue(result["opened"], "Native open/accessible state must update immediately")
            self.assertGreater(result["after"], result["before"] + 1, result)
            self.assertGreater(result["intermediate"], 0, "Role disclosure jumps instantly rather than interpolating visible geometry: " + str(result))
        finally:
            context.close()


if __name__ == "__main__":
    unittest.main()
