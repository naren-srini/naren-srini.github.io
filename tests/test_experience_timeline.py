"""Dated career reading/navigation in real Chrome against an explicit preview URL."""
import json
import os
from pathlib import Path
import unittest
from playwright.sync_api import sync_playwright, expect
from module_failure import AllModuleFailure

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4326").rstrip("/")
ROLES = json.loads((ROOT / "src/data/experience.json").read_text())


class ExperienceTimelineTests(unittest.TestCase):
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
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.errors, [])

    def visit(self, page=None):
        page = page or self.page
        response = page.goto(BASE + "/experience/", wait_until="networkidle")
        self.assertEqual(response.status, 200)
        page.evaluate("document.fonts.ready")
        return page

    def test_every_index_entry_and_role_header_show_exact_dates_and_duration(self):
        self.visit()
        index = self.page.get_by_role("navigation", name="Experience index", exact=True)
        expect(index.get_by_role("link")).to_have_count(13)
        expect(self.page.locator("[data-role-id]")).to_have_count(13)
        for role in ROLES:
            with self.subTest(role=role["id"]):
                link = index.locator(f'a[href="#{role["id"]}"]')
                # Text, not a title attribute or aria-only substitute.
                self.assertIn(role["dates"], " ".join(link.inner_text().split()))
                self.assertIn(role["company"], link.inner_text())
                self.assertIn(role["title"], link.inner_text())
                header = self.page.locator(f'[data-role-id="{role["id"]}"] header')
                self.assertEqual(header.locator("h2").text_content(), role["title"])
                self.assertIn(role["dates"], " ".join(header.inner_text().split()))
                self.assertIn(role["location"], header.inner_text())
                self.assertIn(role["employmentType"], header.inner_text())

    def test_scroll_updates_current_role_without_moving_document_focus_or_history(self):
        self.visit()
        index = self.page.get_by_role("navigation", name="Experience index", exact=True)
        expect(index).to_have_attribute("data-experience-ready", "true")
        self.page.mouse.move(1400, 900)
        history_length = self.page.evaluate("history.length")
        original_url = self.page.url
        self.page.evaluate("document.activeElement?.blur()")
        focused = self.page.evaluate("document.activeElement.tagName")
        scroller = self.page.locator("[data-experience-scroller]")
        for role in ROLES:
            with self.subTest(role=role["id"]):
                y = self.page.locator(f'#{role["id"]}').evaluate("e => {window.scrollTo({top: e.getBoundingClientRect().top + scrollY - 180, behavior: 'instant'}); return scrollY}")
                expect(index.locator('[aria-current="location"]')).to_have_attribute("href", "#" + role["id"])
                expect(self.page.locator("[data-active-role]")).to_have_attribute("id", role["id"])
                self.assertAlmostEqual(self.page.evaluate("scrollY"), y, delta=1)
                self.assertEqual(self.page.url, original_url)
                self.assertEqual(self.page.evaluate("history.length"), history_length)
                self.assertEqual(self.page.evaluate("document.activeElement.tagName"), focused)
        self.assertGreater(scroller.evaluate("e => e.scrollTop"), 0)
        active = index.locator('[aria-current="location"]').bounding_box()
        frame = scroller.bounding_box()
        self.assertGreaterEqual(active["y"], frame["y"] - 1)
        self.assertLessEqual(active["y"] + active["height"], frame["y"] + frame["height"] + 1)

    def test_native_keyboard_jumps_clear_masthead_and_keep_back_forward(self):
        for size in [16, 24, 32]:
            for width in [320, 768, 1440]:
                with self.subTest(default_font=size, width=width):
                    context = self.browser.new_context(viewport={"width": width, "height": 1000}, reduced_motion="reduce")
                    try:
                        page = context.new_page()
                        cdp = context.new_cdp_session(page)
                        cdp.send("Page.enable")
                        cdp.send("Page.setFontSizes", {"fontSizes": {"standard": size, "fixed": size}})
                        self.visit(page)
                        index = page.get_by_role("navigation", name="Experience index", exact=True)
                        links = index.get_by_role("link")
                        links.first.focus()
                        page.keyboard.press("Tab")
                        expect(links.nth(1)).to_be_focused()
                        target = ROLES[3]["id"]
                        index.locator(f'a[href="#{target}"]').focus()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(BASE + "/experience/#" + target)
                        header = page.locator(".site-header").bounding_box()
                        heading = page.locator(f'#{target} h2').bounding_box()
                        self.assertGreaterEqual(heading["y"], header["y"] + header["height"], "Masthead covers native anchor")
                        page.go_back()
                        expect(page).to_have_url(BASE + "/experience/")
                        page.go_forward()
                        expect(page).to_have_url(BASE + "/experience/#" + target)
                        summary = page.locator(f'#{target} summary')
                        summary.focus()
                        page.keyboard.press("Enter")
                        expect(page.locator(f'#{target} details')).to_have_attribute("open", "")
                        page.keyboard.press("Space")
                        expect(page.locator(f'#{target} details')).not_to_have_attribute("open", "")
                    finally:
                        context.close()

    def test_all_native_index_anchors_reach_their_roles_in_both_motion_modes(self):
        for width, motion in [(320, "reduce"), (1440, "no-preference")]:
            with self.subTest(width=width, motion=motion):
                context = self.browser.new_context(viewport={"width": width, "height": 1000}, reduced_motion=motion)
                try:
                    page = self.visit(context.new_page())
                    page.evaluate("document.addEventListener('click', event => {if(event.target.closest('[data-experience-link]')) window.__careerClickPrevented=event.defaultPrevented})")
                    index = page.get_by_role("navigation", name="Experience index", exact=True)
                    for record in ROLES:
                        index.locator(f'a[href="#{record["id"]}"]').click()
                        expect(page).to_have_url(BASE + "/experience/#" + record["id"])
                        self.assertFalse(page.evaluate("window.__careerClickPrevented"))
                        expect(index.locator('[aria-current="location"]')).to_have_attribute("href", "#" + record["id"])
                        header = page.locator(".site-header").bounding_box()
                        heading = page.locator(f'#{record["id"]} h2').bounding_box()
                        self.assertGreaterEqual(heading["y"], header["y"] + header["height"] - 1)
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                finally:
                    context.close()

    def test_auto_follow_yields_to_pointer_and_keyboard_in_index(self):
        self.visit()
        index = self.page.get_by_role("navigation", name="Experience index", exact=True)
        scroller = self.page.locator("[data-experience-scroller]")
        target = self.page.locator("#business-setup-worldwide-frontend-web-developer")
        # Bring the index into its sticky position before moving the pointer.
        self.page.evaluate("window.scrollTo({top: 600, behavior: 'instant'})")
        self.page.mouse.move(160, 300)
        self.assertTrue(index.evaluate("e => e.matches(':hover')"))
        before = scroller.evaluate("e => e.scrollTop")
        target.evaluate("e => window.scrollTo({top:e.getBoundingClientRect().top + scrollY - 180, behavior:'instant'})")
        expect(index.locator('[aria-current="location"]')).to_have_attribute("href", "#business-setup-worldwide-frontend-web-developer")
        self.assertEqual(scroller.evaluate("e => e.scrollTop"), before)
        self.page.mouse.move(1400, 900)
        first = index.get_by_role("link").first
        first.focus()
        before = scroller.evaluate("e => e.scrollTop")
        self.page.locator("#forge-technical-intern-iot").evaluate("e => window.scrollTo({top:e.getBoundingClientRect().top + scrollY - 180, behavior:'instant'})")
        expect(index.locator('[aria-current="location"]')).to_have_attribute("href", "#forge-technical-intern-iot")
        expect(first).to_be_focused()
        self.assertEqual(scroller.evaluate("e => e.scrollTop"), before)

    def test_core_reading_survives_no_javascript_module_failure_and_no_observer(self):
        # Failure is explicitly ALL modules, including bundled/inline production
        # controllers; no-observer remains a distinct, fully enhanced condition.
        for mode in ["no-js", "all-module-failure", "no-observer"]:
            with self.subTest(mode=mode):
                context = self.browser.new_context(viewport={"width": 320, "height": 1000}, java_script_enabled=mode != "no-js", reduced_motion="reduce")
                try:
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    failure = AllModuleFailure(page, BASE + "/experience/") if mode == "all-module-failure" else None
                    if mode == "no-observer":
                        page.add_init_script("window.IntersectionObserver = undefined")
                    self.visit(page)
                    index = page.get_by_role("navigation", name="Experience index", exact=True)
                    expect(index.get_by_role("link")).to_have_count(13)
                    expect(page.locator("[data-role-id]")).to_have_count(13)
                    if mode == "no-observer":
                        expect(index).to_have_attribute("data-experience-ready", "true")
                    else:
                        expect(page.locator("[data-experience-ready]")).to_have_count(0)
                    if failure:
                        failure.assert_applied(self)
                    role = ROLES[3]
                    index.locator(f'a[href="#{role["id"]}"]').click()
                    expect(page).to_have_url(BASE + "/experience/#" + role["id"])
                    summary = page.locator(f'#{role["id"]} summary')
                    summary.focus()
                    page.keyboard.press("Enter")
                    expect(page.locator(f'#{role["id"]} details')).to_have_attribute("open", "")
                    for record in ROLES:
                        with self.subTest(role=record["id"]):
                            article = page.locator(f'[data-role-id="{record["id"]}"]')
                            self.assertTrue(article.evaluate("e=>e.checkVisibility()"))
                            link = index.locator(f'a[href="#{record["id"]}"]')
                            for value in [record["company"], record["title"], record["dates"]]:
                                self.assertIn(value, " ".join(link.inner_text().split()))
                            header = article.locator("header")
                            for value in [record["title"], record["dates"], record["company"], record["location"], record["employmentType"]]:
                                self.assertIn(value, " ".join(header.inner_text().split()))
                            link.click()
                            expect(page).to_have_url(BASE + "/experience/#" + record["id"])
                            expect(article.locator("h2")).to_be_in_viewport()
                            geometry = article.locator("h2").evaluate("""e=>{
                                const header=document.querySelector('.site-header');
                                return {top:e.getBoundingClientRect().top,
                                    clearance:getComputedStyle(header).position==='sticky'?header.getBoundingClientRect().bottom:0,
                                    viewport:innerHeight};
                            }""")
                            self.assertGreaterEqual(geometry["top"], geometry["clearance"] - 1)
                            self.assertLess(geometry["top"], geometry["viewport"])
                            details = article.locator("details")
                            summary = article.locator("summary")
                            if details.get_attribute("open") is None:
                                summary.focus()
                                page.keyboard.press("Enter")
                            expect(details).to_have_attribute("open", "")
                            expect(article.locator(".detail-body")).to_be_visible()
                            rendered = " ".join(article.text_content().split())
                            readable = " ".join(article.inner_text().split())
                            for value in [record["summary"], *record["paragraphs"], *record["bullets"], *record["skills"]]:
                                self.assertIn(" ".join(value.split()), rendered)
                                self.assertIn(" ".join(value.split()), readable)
                            summary.focus()
                            page.keyboard.press("Space")
                            expect(details).not_to_have_attribute("open", "")
                            page.keyboard.press("Enter")
                            expect(details).to_have_attribute("open", "")
                    if mode != "no-observer":
                        expect(page.locator("[data-experience-ready]")).to_have_count(0)
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                    self.assertEqual(errors, [])
                finally:
                    context.close()

    def test_both_themes_and_motion_preferences_retain_readable_current_state(self):
        for theme in ["light", "dark"]:
            for motion in ["no-preference", "reduce"]:
                with self.subTest(theme=theme, motion=motion):
                    context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, color_scheme=theme, reduced_motion=motion)
                    try:
                        page = self.visit(context.new_page())
                        expect(page.locator("html")).to_have_attribute("data-theme", theme)
                        current = page.locator('.experience-index [aria-current="location"]')
                        expect(current).to_have_count(1)
                        duration = current.evaluate("e => getComputedStyle(e, '::before').transitionDuration")
                        self.assertEqual(duration, "0s" if motion == "reduce" else "0.18s, 0.18s, 0.18s")
                        self.assertEqual(page.locator(".experience-index [aria-live]").count(), 0)
                        overlap = page.locator(".role-overlap")
                        expect(overlap).to_have_count(4)
                        self.assertIn("not independent benchmarks", page.locator(".experience-note").inner_text())
                    finally:
                        context.close()

    def test_long_slash_title_wraps_at_separator_not_inside_customer(self):
        page = self.page
        page.set_viewport_size({"width": 320, "height": 1000})
        cdp = self.context.new_cdp_session(page)
        cdp.send("Page.enable")
        cdp.send("Page.setFontSizes", {"fontSizes": {"standard": 32, "fixed": 32}})
        self.visit()
        heading = page.locator("#walmart-omni-customer-fulfillment-associate h2")
        for word in ["Customer", "Fulfillment", "Associate"]:
            rectangles = heading.evaluate("""(e, word) => {
                const walker=document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
                let node;
                while(node=walker.nextNode()) {
                    const start=node.textContent.indexOf(word);
                    if(start<0) continue;
                    const range=document.createRange();
                    range.setStart(node,start);range.setEnd(node,start+word.length);
                    return range.getClientRects().length;
                }
                return 0;
            }""", word)
            self.assertEqual(rectangles, 1, word + " fragments instead of wrapping at the slash")

    def test_timeline_reflows_and_phone_index_scrolls_instead_of_stacking(self):
        for size in [16, 24, 32]:
            for width in [320, 768, 1440]:
                with self.subTest(default_font=size, width=width):
                    context = self.browser.new_context(viewport={"width": width, "height": 1000}, reduced_motion="reduce")
                    try:
                        page = context.new_page()
                        cdp = context.new_cdp_session(page)
                        cdp.send("Page.enable")
                        cdp.send("Page.setFontSizes", {"fontSizes": {"standard": size, "fixed": size}})
                        self.visit(page)
                        self.assertEqual(page.locator("html").evaluate("e => parseFloat(getComputedStyle(e).fontSize)"), size)
                        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                        index = page.get_by_role("navigation", name="Experience index", exact=True)
                        if width < 70 * size:
                            scroller = page.locator("[data-experience-scroller]")
                            self.assertGreater(scroller.evaluate("e => e.scrollWidth-e.clientWidth"), 100)
                            self.assertLess(index.bounding_box()["height"], 30 * size)
                            self.assertEqual(index.evaluate("e => getComputedStyle(e).position"), "static")
                        else:
                            self.assertEqual(index.evaluate("e => getComputedStyle(e).position"), "sticky")
                            self.assertLess(index.bounding_box()["x"], page.locator("[data-role-id]").first.bounding_box()["x"])
                        # Complete text wraps; neither ellipsis nor a fixed-height crop.
                        for label in index.locator("a").all():
                            self.assertLessEqual(label.evaluate("e => e.scrollHeight-e.clientHeight"), 1)
                            self.assertNotEqual(label.evaluate("e => getComputedStyle(e).textOverflow"), "ellipsis")
                        intro = page.locator(".career-entry .entry-intro").first
                        self.assertGreaterEqual(intro.evaluate("e => parseFloat(getComputedStyle(e).fontSize)"), size * .9375)
                    finally:
                        context.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
