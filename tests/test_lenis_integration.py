"""Exercise the shared Lenis controller against the real production document."""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")

class LenisIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_astro_swap_destroys_and_page_load_resumes_one_instance(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference") as context:
            page = context.new_page()
            warnings, errors = [], []
            page.on("console", lambda message: warnings.append(message.text) if message.type == "warning" else None)
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(BASE + "/", wait_until="networkidle")
            page.wait_for_function("document.documentElement.classList.contains('lenis')")
            session = context.new_cdp_session(page)
            def wheel_listeners():
                target = session.send("Runtime.evaluate", {"expression": "window"})["result"]["objectId"]
                return [item for item in session.send("DOMDebugger.getEventListeners", {"objectId": target})["listeners"] if item["type"] == "wheel" and not item["passive"]]
            self.assertEqual(len(wheel_listeners()), 1)
            page.evaluate("document.dispatchEvent(new Event('astro:before-swap'))")
            self.assertFalse(page.evaluate("document.documentElement.classList.contains('lenis')"), "The outgoing instance must be destroyed before Astro replaces the root")
            self.assertEqual(len(wheel_listeners()), 0)
            for _ in range(5):
                page.evaluate("document.dispatchEvent(new Event('astro:page-load'))")
                page.wait_for_function("document.documentElement.classList.contains('lenis')")
                self.assertEqual(len(wheel_listeners()), 1, "Repeated lifecycle events must not duplicate Lenis wheel listeners")
            self.assertEqual(warnings, [])
            self.assertEqual(errors, [])

    def test_vendor_stylesheet_supplies_stopped_state_without_auto_toggle(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference") as context:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            page.wait_for_function("document.documentElement.classList.contains('lenis')")
            state = page.evaluate("""() => {
              const root = document.documentElement;
              root.classList.add('lenis-stopped');
              const overflow = getComputedStyle(root).overflow;
              const transition = getComputedStyle(root).transitionProperty;
              root.classList.remove('lenis-stopped');
              return {overflow, transition, autoToggle:root.classList.contains('lenis-autoToggle')};
            }""")
            self.assertEqual(state["overflow"], "clip", "The matching vendor stylesheet must be included globally")
            self.assertFalse(state["autoToggle"])
            self.assertNotIn("overflow", state["transition"])

    def test_real_wheel_is_interpolated_and_native_anchor_interrupts_inertia(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference") as context:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            page.wait_for_function("document.documentElement.classList.contains('lenis')")
            page.evaluate("""() => {
              window.__lenisWheel={ys:[],done:false,input:null};
              addEventListener('wheel',e=>queueMicrotask(()=>{
                window.__lenisWheel.input={trusted:e.isTrusted,prevented:e.defaultPrevented};
              }),{once:true,passive:true});
              const start=performance.now();
              function frame(now){
                window.__lenisWheel.ys.push(scrollY);
                if(now-start>=1700)window.__lenisWheel.done=true;
                else requestAnimationFrame(frame);
              }
              requestAnimationFrame(frame);
            }""")
            page.mouse.move(1100, 500)
            page.mouse.wheel(0, 400)
            page.wait_for_function("window.__lenisWheel.done", timeout=6000)
            state = page.evaluate("window.__lenisWheel")
            self.assertTrue(state["input"]["trusted"])
            self.assertTrue(state["input"]["prevented"])
            self.assertGreaterEqual(len({round(y, 1) for y in state["ys"] if 1 < y < 399}), 3)
            self.assertAlmostEqual(state["ys"][-1], 400, delta=2)
            print({"wheel_samples": len(state["ys"]), "distinct_intermediate_positions": len({round(y, 1) for y in state["ys"] if 1 < y < 399}), "settled_y": state["ys"][-1]})
            page.goto(BASE + '/about/', wait_until='networkidle')
            page.locator('details.story-process > summary').click()
            jump = page.locator('[data-delivery-link="design"]')
            jump.scroll_into_view_if_needed()
            page.mouse.wheel(0, 200)
            page.evaluate("""() => {
              window.__nativeAnchorEnd=null;
              function finished(){
                if(location.hash!=='#delivery-design')return;
                const target=document.querySelector('#delivery-design');
                const candidate={top:target.getBoundingClientRect().top,
                  offset:parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)+parseFloat(getComputedStyle(target).scrollMarginTop)};
                if(Math.abs(candidate.top-candidate.offset)>=3)return;
                window.__nativeAnchorEnd=candidate;
                removeEventListener('scrollend',finished);
              }
              addEventListener('scrollend',finished);
            }""")
            jump.click()
            page.wait_for_function("location.hash==='#delivery-design' && window.__nativeAnchorEnd && Math.abs(window.__nativeAnchorEnd.top-window.__nativeAnchorEnd.offset)<3", timeout=6000)
            state = page.evaluate("""() => ({y:scrollY,top:document.querySelector('#delivery-design').getBoundingClientRect().top,
              header:document.querySelector('.site-header').getBoundingClientRect().bottom,
              focused:document.activeElement?.textContent?.trim(),bodyTransform:getComputedStyle(document.body).transform,
              mainTransform:getComputedStyle(document.querySelector('main')).transform})""")
            self.assertGreaterEqual(state["top"], state["header"])
            self.assertLess(state['top'],1000)
            self.assertEqual(state["bodyTransform"], "none")
            self.assertEqual(state["mainTransform"], "none")
            page.evaluate("""() => new Promise(resolve=>{
              const start=performance.now(), initial=scrollY; let moved=false;
              function frame(now){moved ||= Math.abs(scrollY-initial)>2;
                if(now-start>=1200)resolve(window.__anchorDrift=moved);else requestAnimationFrame(frame)}
              requestAnimationFrame(frame);
            })""")
            self.assertFalse(page.evaluate("window.__anchorDrift"), "Stale wheel inertia must not pull the reader away from the native fragment")

    def test_reduced_motion_and_phone_restore_native_scroll_live(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference") as context:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            page.wait_for_function("document.documentElement.classList.contains('lenis')")
            page.emulate_media(reduced_motion="reduce")
            page.wait_for_function("!document.documentElement.classList.contains('lenis')")
            self.assertEqual(page.evaluate("getComputedStyle(document.documentElement).scrollBehavior"), "auto")
            page.evaluate("addEventListener('wheel', e=>queueMicrotask(()=>window.__nativePrevented=e.defaultPrevented), {once:true,passive:true})")
            page.mouse.move(1100, 500)
            page.mouse.wheel(0, 250)
            page.wait_for_function("typeof window.__nativePrevented === 'boolean'")
            self.assertFalse(page.evaluate("window.__nativePrevented"))
            page.emulate_media(reduced_motion="no-preference")
            page.wait_for_function("document.documentElement.classList.contains('lenis')")
            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_function("!document.documentElement.classList.contains('lenis')")
        with self.browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, reduced_motion="no-preference") as context:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            self.assertFalse(page.evaluate("document.documentElement.classList.contains('lenis')"))
            self.assertEqual(page.evaluate("typeof window.lenisVersion"), "undefined", "Cold phone loads must not construct the optional vendor")
            page.locator('details.legacy-delivery-links > summary').click()
            page.locator('a[href="/about/#delivery-discover"]').click()
            expect(page).to_have_url(BASE + '/about/#delivery-discover')
            expect(page.locator('details.story-process')).to_have_attribute('open', '')
            expect(page.locator('[data-delivery-stage]')).to_have_count(7)
            page.locator('[data-delivery-link="design"]').click()
            page.wait_for_function("location.hash==='#delivery-design' && document.querySelector('#delivery-design').getBoundingClientRect().top<innerHeight")

    def test_modal_suspends_lenis_and_restores_one_instance_after_close(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 600}, reduced_motion="no-preference") as context:
            page = context.new_page()
            page.goto(BASE + "/work/", wait_until="networkidle")
            page.wait_for_function("document.documentElement.classList.contains('lenis')")
            trigger = page.locator("[data-product-open]").first
            trigger.scroll_into_view_if_needed()
            trigger.click()
            dialog = page.locator("dialog[open]")
            expect(dialog).to_be_visible()
            self.assertTrue(dialog.evaluate("e=>e.matches(':modal')"))
            self.assertFalse(page.evaluate("document.documentElement.classList.contains('lenis')"))
            expect(page.locator("body")).to_have_css("position", "fixed")
            page.set_viewport_size({'width':1440,'height':500})
            self.assertFalse(page.evaluate("document.documentElement.classList.contains('lenis')"))
            scroller = dialog.locator(".product-dialog-body")
            scroller.evaluate("e=>e.scrollTop=150")
            self.assertGreater(scroller.evaluate("e=>e.scrollTop"), 0)
            page.keyboard.press("Escape")
            expect(dialog).not_to_be_visible()
            expect(page.locator("body")).not_to_have_css("position", "fixed")
            page.wait_for_function("document.documentElement.classList.contains('lenis')")
            expect(trigger).to_be_focused()

    def test_real_navigation_keeps_native_documents_and_no_console_warnings(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference") as context:
            page = context.new_page()
            warnings, errors = [], []
            page.on("console", lambda message: warnings.append(message.text) if message.type in ["warning", "error"] else None)
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(BASE + "/", wait_until="networkidle")
            for destination in ["/work/", "/research/", "/experience/", "/about/", "/connect/", "/"]:
                page.evaluate("window.__outgoingLenisDocument=true")
                page.locator(f'.site-header nav a[href="{destination}"]').click()
                page.wait_for_url(BASE + destination, wait_until="networkidle")
                page.wait_for_function("document.documentElement.classList.contains('lenis')")
                self.assertTrue(page.evaluate("window.__outgoingLenisDocument===undefined"))
                expect(page.locator("main h1")).to_be_visible()
            self.assertEqual(warnings, [])
            self.assertEqual(errors, [])

    def test_missing_optional_browser_api_keeps_content_and_native_links(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}) as context:
            page = context.new_page()
            page.add_init_script("Object.defineProperty(window, 'ResizeObserver', {value:undefined,configurable:true})")
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(BASE + "/", wait_until="networkidle")
            self.assertFalse(page.evaluate("document.documentElement.classList.contains('lenis')"))
            expect(page.locator("main h1")).to_have_text("Naren Srini.")
            page.get_by_role("link", name="View my work", exact=True).click()
            page.wait_for_url(BASE + "/work/")
            expect(page.locator("main h1")).to_have_text("Work")
            self.assertEqual(errors, [])

    def test_native_experience_index_cancels_outer_inertia(self):
        with self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference") as context:
            page = context.new_page()
            page.goto(BASE + "/experience/", wait_until="networkidle")
            page.wait_for_function("document.documentElement.classList.contains('lenis')")
            page.evaluate("scrollTo({top:1000,behavior:'instant'})")
            page.wait_for_function("Math.abs(scrollY-1000)<1")
            page.mouse.move(1100, 700)
            page.mouse.wheel(0, 600)
            page.wait_for_function("scrollY>1040 && scrollY<1550")
            scroller = page.locator("[data-experience-scroller]")
            box = scroller.bounding_box()
            page.mouse.move(box["x"] + box["width"] / 2, box["y"] + min(100, box["height"] / 2))
            page.evaluate("""() => {
              const el=document.querySelector('[data-experience-scroller]');
              addEventListener('wheel', e=>{
                window.__indexWheel={outer:scrollY,inner:el.scrollTop,delta:e.deltaY,
                  remaining:el.scrollHeight-el.clientHeight-el.scrollTop,
                  inIndex:e.composedPath().includes(el),prevented:null,done:false};
                queueMicrotask(()=>window.__indexWheel.prevented=e.defaultPrevented);
                const start=performance.now();
                function frame(now){
                  if(now-start>=1200){window.__indexWheel.finalOuter=scrollY;
                    window.__indexWheel.finalInner=el.scrollTop;window.__indexWheel.done=true}
                  else requestAnimationFrame(frame);
                }
                requestAnimationFrame(frame);
              },{once:true,passive:true,capture:true});
            }""")
            page.mouse.wheel(0, 150)
            page.wait_for_function("window.__indexWheel?.done", timeout=6000)
            state = page.evaluate("window.__indexWheel")
            self.assertTrue(state["inIndex"], state)
            self.assertFalse(state["prevented"], state)
            self.assertAlmostEqual(state["finalOuter"], state["outer"], delta=2, msg=str(state))
            self.assertGreater(state["remaining"], 10, state)
            self.assertGreaterEqual(state["finalInner"] - state["inner"], min(150, state["remaining"]) - 2, state)

if __name__ == "__main__":
    unittest.main()
