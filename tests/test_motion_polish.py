"""Motion continuity through actual native Chrome navigations and interactions."""
import os
import unittest
from playwright.sync_api import sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
PROBE = """window.__transitionProbe={seen:false,finished:false,animations:[]};
window.addEventListener('pagereveal',event=>{
 const s=window.__transitionProbe={seen:false,finished:false,animations:[]};s.seen=Boolean(event.viewTransition);
 if(!event.viewTransition){s.finished=true;return;}
 event.viewTransition.ready.then(()=>{s.animations=document.getAnimations().map(a=>({name:a.animationName||a.id,pseudo:a.effect?.pseudoElement,duration:a.effect?.getComputedTiming().duration,frames:a.effect?.getKeyframes()}));},e=>s.error=String(e));
 event.viewTransition.finished.then(()=>s.finished=true);
});"""


class MotionPolishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_long_page_navigation_fades_without_morphing_document_geometry(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference")
        try:
            page = context.new_page()
            page.add_init_script(PROBE)
            page.goto(BASE + "/about/", wait_until="networkidle")
            page.locator('details.story-process > summary').click()
            page.locator('.footer-index a[href="/connect/"]').click()
            page.wait_for_url("**/connect/")
            page.wait_for_function("window.__transitionProbe.finished")
            motion = page.evaluate("window.__transitionProbe")
            self.assertTrue(motion["seen"], "A real native page transition must run")
            self.assertNotIn("error", motion)
            incoming = [a for a in motion["animations"] if (a.get("pseudo") or "").startswith("::view-transition-new(")]
            self.assertTrue(incoming, "Do not fix a rough transition by disabling page continuity")
            for animation in motion["animations"]:
                if not (animation.get("pseudo") or "").startswith("::view-transition-group("):
                    continue
                if animation.get("pseudo") == "::view-transition-group(portfolio-current-section)":
                    # The explicitly named small navigation rule may travel;
                    # document/masthead group geometry must still never morph.
                    marker = page.locator("header .current-section-indicator")
                    self.assertEqual(marker.count(), 1)
                    box = marker.bounding_box()
                    header_box = page.locator(".site-header").bounding_box()
                    self.assertLessEqual(box["height"], 3)
                    self.assertLessEqual(box["width"], 140)
                    self.assertGreaterEqual(box["y"], header_box["y"])
                    self.assertLessEqual(box["y"] + box["height"], header_box["y"] + header_box["height"])
                    continue
                for property_name in ["transform", "width", "height"]:
                    values = {frame[property_name] for frame in animation["frames"] if property_name in frame}
                    self.assertLessEqual(len(values), 1, f"Navigation morphs a long document's {property_name}: {animation}")
        finally:
            context.close()


    def test_delivery_scroll_state_never_replaces_or_animates_reading_content(self):
        from playwright.sync_api import expect
        for preference in ["no-preference", "reduce"]:
            with self.subTest(preference=preference):
                context = self.browser.new_context(reduced_motion=preference)
                try:
                    page = context.new_page()
                    page.goto(BASE + "/about/", wait_until="networkidle")
                    page.locator('details.story-process > summary').click()
                    chapters = page.locator(".delivery-chapters")
                    before = chapters.inner_text()
                    page.locator("#delivery-design").evaluate("e=>scrollTo({top:scrollY+e.getBoundingClientRect().top-140,behavior:'instant'})")
                    expect(page.locator('[data-delivery-link="design"]')).to_have_attribute('aria-current','step')
                    self.assertEqual(chapters.inner_text(), before)
                    self.assertEqual(chapters.evaluate("e=>e.getAnimations({subtree:true}).length"), 0)
                    self.assertEqual(chapters.evaluate("e=>getComputedStyle(e).opacity"), "1")
                    self.assertEqual(chapters.evaluate("e=>getComputedStyle(e).transform"), "none")
                finally:
                    context.close()

    def test_research_feedback_deduplicates_input_and_change_without_delaying_decisions(self):
        for preference in ["no-preference", "reduce"]:
            with self.subTest(preference=preference):
                context = self.browser.new_context(reduced_motion=preference)
                try:
                    page = context.new_page()
                    page.goto(BASE + "/research/safety-signals/", wait_until="networkidle")
                    page.locator("[data-research-explorer]").evaluate("""root => {
                      const initial=root.querySelector('.research-explorer__result').getAnimations().length;
                      root.querySelector('form').addEventListener('input', () => {
                        const panel=root.querySelector('.research-explorer__result');
                        const scenario=root.querySelector('[data-lab-scenario]:checked');
                        const first=panel.getAnimations()[0];
                        const action=root.querySelector('[data-lab-action]').textContent;
                        const count=panel.getAnimations().length;
                        scenario.dispatchEvent(new Event('change',{bubbles:true}));
                        const deduplicated=panel.getAnimations()[0]===first;
                        root.querySelector('form').reset();
                        window.__radioFeedback = {initial,action,count,deduplicated,reset:root.querySelector('[data-lab-action]').textContent,resetCount:panel.getAnimations().length,oldState:first?.playState,opacity:getComputedStyle(panel).opacity};
                      }, {once:true});
                    }""")
                    page.get_by_role("radio", name="Disallowed request", exact=True).click()
                    result = page.evaluate("window.__radioFeedback")
                    self.assertEqual(result["initial"], 0, "Initial reading must not replay an entrance")
                    self.assertEqual(result["action"], "Block")
                    self.assertEqual(result["reset"], "Allow")
                    self.assertEqual(result["opacity"], "1")
                    self.assertEqual(result["count"], 1 if preference == "no-preference" else 0)
                    self.assertEqual(result["resetCount"], 1 if preference == "no-preference" else 0)
                    self.assertTrue(result["deduplicated"], "One native selection emits input and change, not two entrances")
                    if preference == "no-preference":
                        self.assertEqual(result["oldState"], "idle")
                finally:
                    context.close()


    def test_quiet_link_and_control_feedback_preserves_hit_areas_in_both_motion_modes(self):
        cases = [("/connect/", '.footer-index a[href="/work/"]', "color"), ("/research/safety-signals/", ".research-explorer__reset", "border-color")]
        for preference in ["no-preference", "reduce"]:
            for path, selector, property_name in cases:
                with self.subTest(preference=preference, selector=selector):
                    context = self.browser.new_context(reduced_motion=preference)
                    try:
                        page = context.new_page()
                        page.goto(BASE + path, wait_until="networkidle")
                        target = page.locator(selector)
                        self.assertEqual(target.count(), 1)
                        target.scroll_into_view_if_needed()
                        page.mouse.move(0, 0)
                        # Stable endpoints plus this property's own duration;
                        # no assumption that a 140ms hover survives a CDP trip.
                        read_settled = """async (element, property) => {
                          getComputedStyle(element).getPropertyValue(property);
                          await Promise.allSettled(element.getAnimations().map(a => a.finished));
                          const style = getComputedStyle(element);
                          const properties = style.transitionProperty.split(',').map(p => p.trim());
                          const durations = style.transitionDuration.split(',').map(value =>
                            parseFloat(value) * (value.trim().endsWith('ms') ? 1 : 1000));
                          // CSS repeats the duration list; the last matching
                          // property (or all) wins, not the list's maximum.
                          const duration = properties.reduce((found, name, index) =>
                            name === property || name === 'all'
                              ? durations[index % durations.length] : found, null);
                          const rect = element.getBoundingClientRect();
                          return {value:style.getPropertyValue(property), duration,
                            hovered:element.matches(':hover'),
                            rect:{x:rect.x,y:rect.y,width:rect.width,height:rect.height}};
                        }"""
                        before = target.evaluate(read_settled, property_name)
                        self.assertFalse(before["hovered"])
                        target.hover()
                        after = target.evaluate(read_settled, property_name)
                        self.assertTrue(after["hovered"])
                        self.assertNotEqual(before["value"], after["value"], f"Hover supplies no computed {property_name} feedback")
                        for state in [before, after]:
                            self.assertIsNotNone(state["duration"], f"No transition maps to {property_name}")
                            self.assertGreater(state["duration"], 0, f"{property_name}'s own transition is instantaneous")
                            self.assertLessEqual(state["duration"], 200, f"{property_name}'s own transition exceeds 200ms")
                        for dimension in ["x", "y", "width", "height"]:
                            self.assertAlmostEqual(before["rect"][dimension], after["rect"][dimension], delta=0.25, msg="A hover must not move its hit target")
                    finally:
                        context.close()


    def test_mobile_delivery_follow_stops_when_reduced_motion_is_enabled(self):
        context = self.browser.new_context(viewport={"width":390,"height":844}, reduced_motion="no-preference")
        try:
            page = context.new_page()
            page.goto(BASE + "/about/", wait_until="networkidle")
            page.locator('details.story-process > summary').click()
            page.locator('[data-delivery-scroller]').evaluate("""s=>{
                window.__followCalls=[];const original=s.scrollTo;
                s.scrollTo=function(options){window.__followCalls.push(options);return original.call(this,options)};
            }""")
            page.locator('#delivery-handover').evaluate("e=>scrollTo({top:scrollY+e.getBoundingClientRect().top-220,behavior:'instant'})")
            page.wait_for_function("window.__followCalls.some(c=>c.behavior==='smooth')")
            page.emulate_media(reduced_motion="reduce")
            page.wait_for_function("window.__followCalls.some(c=>c.behavior==='instant'||c.behavior==='auto')")
            self.assertTrue(page.evaluate("window.__followCalls.some(c=>c.behavior==='instant'||c.behavior==='auto')"), "Changing to reduced motion must stop the in-flight navigator follow")
            position = page.locator('[data-delivery-scroller]').evaluate('s=>s.scrollLeft')
            page.wait_for_timeout(200)
            self.assertAlmostEqual(page.locator('[data-delivery-scroller]').evaluate('s=>s.scrollLeft'), position, delta=1)
            self.assertEqual(page.locator('.delivery-chapters').evaluate('e=>getComputedStyle(e).transform'), 'none')
        finally:
            context.close()

    def test_delivery_reading_and_scroll_state_survive_missing_animation_api(self):
        from playwright.sync_api import expect
        context = self.browser.new_context(reduced_motion="no-preference")
        try:
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.add_init_script('Element.prototype.animate=undefined')
            page.goto(BASE + "/about/", wait_until="networkidle")
            page.locator('details.story-process > summary').click()
            page.locator('#delivery-build').evaluate("e=>scrollTo({top:scrollY+e.getBoundingClientRect().top-140,behavior:'instant'})")
            expect(page.locator('[data-delivery-link="build"]')).to_have_attribute('aria-current','step')
            expect(page.locator('[data-delivery-stage]')).to_have_count(7)
            expect(page.locator('#delivery-build')).to_contain_text('A working sandbox, demonstrations and concrete feedback.')
            self.assertEqual(errors, [])
        finally:
            context.close()

    def test_motion_shell_is_consistent_across_content_and_utility_routes(self):
        from test_navigation import EXISTING_ROUTES
        for preference in ["no-preference", "reduce"]:
            context = self.browser.new_context(reduced_motion=preference)
            try:
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                for path in EXISTING_ROUTES + ["/404.html"]:
                    with self.subTest(preference=preference, path=path):
                        response = page.goto(BASE + path, wait_until="networkidle")
                        self.assertIn(response.status, [200, 404] if path == "/404.html" else [200])
                        self.assertEqual(page.locator("html").evaluate("e=>getComputedStyle(e).viewTransitionName"), "root")
                        self.assertEqual(page.locator("main").evaluate("e=>getComputedStyle(e).viewTransitionName"), "none")
                        self.assertEqual(page.locator(".site-header").evaluate("e=>getComputedStyle(e).viewTransitionName"), "portfolio-masthead")
                        self.assertEqual(page.locator("html").evaluate("e=>getComputedStyle(e).scrollBehavior"), "smooth" if preference == "no-preference" else "auto")
                self.assertEqual(errors, [])
            finally:
                context.close()

    def test_native_anchor_reading_position_survives_back_and_forward(self):
        from playwright.sync_api import expect
        for preference in ["no-preference", "reduce"]:
            for width in [390, 1440]:
                with self.subTest(preference=preference, width=width):
                    context = self.browser.new_context(viewport={"width": width, "height": 1000}, reduced_motion=preference)
                    try:
                        page = context.new_page()
                        page.set_default_timeout(5000)
                        errors = []
                        page.on("pageerror", lambda error: errors.append(str(error)))
                        page.add_init_script(PROBE)
                        page.goto(BASE + "/research/safety-signals/", wait_until="networkidle")
                        self.assertEqual(page.evaluate("history.scrollRestoration"), "auto")
                        # Near the endpoint is not finished: the old <2px check
                        # sampled 1618 while native scrolling departed at 1620.
                        # Arm before clicking so instant/reduced motion also
                        # observes the real document scrollend, not a timer.
                        page.evaluate("""() => {
                            window.__evidenceScrollEnded = false;
                            document.addEventListener('scrollend', () => {
                                const e = document.getElementById('evidence');
                                const padding = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop);
                                const margin = parseFloat(getComputedStyle(e).scrollMarginTop);
                                if (location.hash === '#evidence' && Math.abs(e.getBoundingClientRect().top - padding - margin) < 2) {
                                    window.__evidenceScrollEnded = true;
                                }
                            });
                        }""")
                        page.locator('a[href="#evidence"]').click()
                        page.wait_for_function("window.__evidenceScrollEnded")
                        page.wait_for_function("()=>{const e=document.getElementById('evidence');return Math.abs(e.getBoundingClientRect().top-parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)-parseFloat(getComputedStyle(e).scrollMarginTop))<2}")
                        position = page.evaluate("scrollY")
                        # Locator.click can auto-scroll a sticky header's link,
                        # changing the history position before navigation. Click
                        # its measured, already-visible viewport hit area instead.
                        if width == 390:
                            box = page.locator(".menu-toggle").bounding_box()
                            page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
                        box = page.locator('#primary-navigation a[href="/research/"]').bounding_box()
                        page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
                        page.wait_for_url("**/research/")
                        page.wait_for_function("window.__transitionProbe.finished")
                        forward_position = page.evaluate("scrollY")
                        page.go_back(wait_until="load")
                        page.wait_for_url("**/research/safety-signals/#evidence")
                        page.wait_for_function("y=>Math.abs(scrollY-y)<2", arg=position)
                        expect(page.locator("#evidence")).to_be_in_viewport()
                        page.go_forward(wait_until="load")
                        page.wait_for_url("**/research/")
                        page.wait_for_function("y=>Math.abs(scrollY-y)<2", arg=forward_position)
                        expect(page.locator("main h1")).to_be_visible()
                        self.assertEqual(errors, [])
                    finally:
                        context.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
