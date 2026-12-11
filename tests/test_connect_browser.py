"""Real browser acceptance of cross-document arrivals and Connect navigation."""
import json
import os
import tempfile
from pathlib import Path
import unittest
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
CAPTURE = Path(os.environ.get("REVISION_EVIDENCE", str(Path(tempfile.gettempdir()) / "portfolio-connect-evidence")))
PROBE = """window.addEventListener('pagereveal', e=>{
 const sequence=Number(sessionStorage.getItem('test-pagereveal-sequence') || 0)+1;
 sessionStorage.setItem('test-pagereveal-sequence', String(sequence));
 window.__arrival={native:!!e.viewTransition,frames:[],sequence};
 if (!e.viewTransition) return;
 e.viewTransition.ready.then(()=>{
  const a=document.getAnimations().find(a=>a.effect?.pseudoElement==='::view-transition-new(root)');
  window.__arrival.animation=a ? {timing:a.effect.getTiming(),keyframes:a.effect.getKeyframes()} : null;
  const start=performance.now();
  const tick=()=>{const t=performance.now()-start;
   window.__arrival.frames.push({ms:t,opacity:getComputedStyle(document.documentElement,'::view-transition-new(root)').opacity,
      transform:getComputedStyle(document.documentElement,'::view-transition-new(root)').transform});
   if(t<440 || window.__arrival.frames.length<=10) requestAnimationFrame(tick);
  };requestAnimationFrame(tick);
 });
});"""

class RevisionBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(channel="chrome", headless=True)
    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1440, "height": 960})
        self.page = self.context.new_page()
    def tearDown(self):
        self.context.close()

    def test_static_legacy_redirect_reaches_canonical_and_is_excluded(self):
        response = self.context.request.get(BASE + "/contact/")
        self.assertEqual(response.status, 200)
        content = response.text()
        self.assertIn('http-equiv="refresh"', content)
        self.assertIn('name="robots" content="noindex"', content)
        self.assertIn('href="https://naren-srini.github.io/connect/"', content)
        self.assertIn('href="/connect/"', content)
        self.page.goto(BASE + "/contact/")
        expect(self.page).to_have_url(BASE + "/connect/")
        expect(self.page.locator("main h1")).to_have_text("Connect")
        sitemap = self.context.request.get(BASE + "/sitemap-0.xml").text()
        self.assertNotIn("/contact/", sitemap)
        self.assertIn("/connect/", sitemap)
        indexed = self.page.evaluate("""async () => {
          const pagefind = await import('/pagefind/pagefind.js');
          const result = await pagefind.search('LinkedIn GitHub');
          return await Promise.all(result.results.map(async match => (await match.data()).url));
        }""")
        self.assertIn("/connect/", indexed)
        self.assertNotIn("/contact/", indexed)

    def test_connect_profiles_are_named_and_placeholders_are_not_links(self):
        self.page.goto(BASE + "/connect/")
        main = self.page.locator("main")
        for platform, url in [("LinkedIn", "https://www.linkedin.com/in/snarayanan-dev/"),("GitHub", "https://github.com/naren-srini")]:
            link = main.get_by_role("link", name=f"{platform} profile of Naren Srini", exact=True)
            expect(link).to_have_attribute("href", url)
            expect(link.locator("svg")).to_have_count(2)
        expect(main.locator('.contact-channel')).to_have_count(2)
        for platform in ["Google Scholar", "Stack Overflow"]:
            expect(main.locator(".contact-channel").filter(has_text=platform)).to_have_count(0)
        expect(main.get_by_text('Profile link coming soon')).to_have_count(0)
        expect(main.get_by_role("link", name="Connect", exact=True)).to_have_count(0)
        CAPTURE.mkdir(parents=True, exist_ok=True)
        for width in [390, 1440]:
            self.page.set_viewport_size({"width": width, "height": 960})
            self.page.screenshot(path=str(CAPTURE / f"connect-{width}.png"), full_page=True, animations="disabled")

    def test_connect_canonical_metadata_breadcrumb_and_primary_footer_navigation(self):
        self.page.goto(BASE + "/connect/")
        self.assertEqual(self.page.title(), "Connect — Naren Srini")
        for selector, attr, expected in [
            ('link[rel="canonical"]', "href", "https://naren-srini.github.io/connect/"),
            ('meta[property="og:url"]', "content", "https://naren-srini.github.io/connect/"),
            ('meta[property="og:title"]', "content", "Connect — Naren Srini"),
        ]:
            expect(self.page.locator(selector)).to_have_attribute(attr, expected)
        for selector in ['meta[name="description"]', 'meta[property="og:description"]']:
            self.assertIn("Connect", self.page.locator(selector).get_attribute("content"))
        expect(self.page.get_by_role("navigation", name="Breadcrumb").locator("li")).to_have_text(["Home", "Connect"])
        for name in ["Main navigation", "Footer navigation"]:
            expect(self.page.get_by_role("navigation", name=name).get_by_role("link", name="Connect", exact=True)).to_have_attribute("href", "/connect/")

    def test_home_actions_responsive_and_exact_bio(self):
        expected = json.loads((ROOT / "tests/fixtures/homepage-bio.json").read_text())["paragraphs"]
        CAPTURE.mkdir(parents=True, exist_ok=True)
        for width in [320, 390, 768, 1440]:
            with self.subTest(width=width):
                self.page.set_viewport_size({"width":width,"height":960})
                self.page.goto(BASE + "/", wait_until="load")
                expect(self.page.locator('.product-bio')).to_have_count(0)
                self.assertNotIn(expected[0], self.page.locator('main').text_content())
                actions = self.page.locator(".intro-actions")
                expect(actions.locator("a.button.primary[href='/work/']")).to_be_visible()
                for label, href in [("About me", "/about/"),("Connect", "/connect/")]:
                    expect(actions.locator(".secondary-actions").get_by_role("link", name=label)).to_have_attribute("href",href)
                self.page.screenshot(path=str(CAPTURE / f"home-{width}.png"), animations="disabled")
                about, connect = actions.locator(".secondary-actions a").all()
                first, second = about.bounding_box(), connect.bounding_box()
                self.assertAlmostEqual(first["y"], second["y"], delta=1)
                self.assertLessEqual(first["x"] + first["width"] + 10, second["x"])
                self.assertEqual(actions.locator("a.button.primary").count(), 1)
                self.assertNotEqual(actions.locator("a.button.primary").evaluate("e => getComputedStyle(e).backgroundColor"), about.evaluate("e => getComputedStyle(e).backgroundColor"))
                self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                about.click()
                expect(self.page).to_have_url(BASE + '/about/')
                self.assertEqual(self.page.locator('[data-approved-bio] > p').all_text_contents(), expected)

    def test_experience_13_records_and_qualifications_remain(self):
        self.page.goto(BASE + "/experience/")
        roles = json.loads((ROOT / "src/data/experience.json").read_text())
        expect(self.page.locator("[data-role-id]")).to_have_count(13)
        note = self.page.locator(".experience-note")
        expect(note.locator("a")).to_have_count(0)
        expect(note).to_contain_text("Some roles overlap in time")
        expect(note).to_contain_text("not independent benchmarks")
        for role in roles:
            entry = self.page.locator(f'[data-role-id="{role["id"]}"]')
            text = " ".join(entry.text_content().split())
            for field in [role["title"],role["company"],role["summary"],*role["paragraphs"],*role["bullets"],*role["skills"]]:
                self.assertIn(" ".join(field.split()),text)
            self.assertIn(role["dates"], " ".join(self.page.locator(f'a[href="#{role["id"]}"]').first.text_content().split()))

    def test_cross_document_arrival_has_delayed_rise_and_fade(self):
        self.page.add_init_script(PROBE)
        self.page.goto(BASE + "/", wait_until="load")
        self.page.locator("#primary-navigation a[href='/work/']").click()
        expect(self.page).to_have_url(BASE + "/work/")
        self.page.wait_for_function("window.__arrival?.frames.length > 10")
        a = self.page.evaluate("window.__arrival")
        self.assertTrue(a["native"])
        self.assertIsNotNone(a["animation"])
        frames = a["animation"]["keyframes"]
        self.assertEqual(a["animation"]["timing"]["delay"], 40)
        self.assertEqual(a["animation"]["timing"]["duration"], 260)
        self.assertTrue(any("transform" in f and "translateY" in f["transform"] for f in frames), a)
        self.assertTrue(any(float(f["opacity"]) < 1 for f in a["frames"] if f["opacity"] not in ("", "auto")), a)
        intermediate = [f for f in a["frames"] if f["opacity"] not in ("", "auto") and 0 < float(f["opacity"]) < 1]
        self.assertGreaterEqual(len({f["opacity"] for f in intermediate}), 3, a)
        self.assertTrue(all(f["transform"] not in ("none", "matrix(1, 0, 0, 1, 0, 0)") for f in intermediate), a)
        CAPTURE.mkdir(parents=True, exist_ok=True)
        (CAPTURE / "arrival-samples.json").write_text(json.dumps(a,indent=2))

    def test_interrupted_arrival_settles_on_latest_destination_without_replaying_children(self):
        self.page.add_init_script(PROBE)
        # Native pointer hit-testing can wait for the snapshot to finish. Arm the
        # second native link activation in the incoming document itself so the
        # interruption is proven at a rendered intermediate frame, not assumed.
        self.page.add_init_script("""window.addEventListener('pagereveal', e => {
          if (location.pathname !== '/work/' || !e.viewTransition) return;
          e.viewTransition.ready.then(() => {
            const tick = () => {
              const a = document.getAnimations().find(a => a.effect?.pseudoElement === '::view-transition-new(root)');
              const opacity = Number(getComputedStyle(document.documentElement, '::view-transition-new(root)').opacity);
              if (a?.playState === 'running' && opacity > .05 && opacity < .95) {
                sessionStorage.setItem('test-arrival-interruption', JSON.stringify({opacity, playState:a.playState, currentTime:a.currentTime}));
                document.querySelector('#primary-navigation a[href="/research/"]').click();
              } else if (a) requestAnimationFrame(tick);
            }; requestAnimationFrame(tick);
          });
        });""")
        self.page.goto(BASE + "/",wait_until="load")
        self.page.locator("#primary-navigation a[href='/work/']").click()
        expect(self.page).to_have_url(BASE + "/research/")
        interrupted = self.page.evaluate("JSON.parse(sessionStorage.getItem('test-arrival-interruption'))")
        self.assertEqual(interrupted["playState"], "running")
        self.assertGreater(interrupted["opacity"], .05)
        self.assertLess(interrupted["opacity"], .95)
        CAPTURE.mkdir(parents=True, exist_ok=True)
        (CAPTURE / "interruption-sample.json").write_text(json.dumps(interrupted, indent=2))
        expect(self.page.locator("main h1")).to_be_visible()
        self.assertTrue(self.page.evaluate("window.__arrival.native"))
        self.assertEqual(self.page.locator("[data-home-intro]").count(),0)
        self.assertEqual(self.page.locator("[data-motion-reveal][data-motion-pending]").count(),0)

    def test_first_home_from_work_uses_snapshot_without_duplicate_intro(self):
        self.page.add_init_script(PROBE)
        self.page.goto(BASE + "/work/", wait_until="load")
        self.assertIsNone(self.page.evaluate("sessionStorage.getItem('naren-portfolio-home-seen:v1')"))
        self.page.locator("#primary-navigation a[href='/']").click()
        expect(self.page).to_have_url(BASE + "/")
        self.page.wait_for_function("window.__arrival?.animation")
        self.assertTrue(self.page.evaluate("window.__arrival.native"))
        self.assertIsNone(self.page.locator("html").get_attribute("data-home-entry"))
        self.assertEqual(self.page.locator("[data-home-intro]").evaluate("e => getComputedStyle(e).animationName"), "none")
        self.assertEqual(self.page.locator("[data-home-intro]").evaluate("e => getComputedStyle(e).opacity"), "1")
        self.assertEqual(self.page.locator("[data-home-intro]").evaluate("e => getComputedStyle(e).transform"), "none")

    def test_icon_utilities_keep_names_tooltips_and_visible_primary_navigation(self):
        self.page.goto(BASE + "/connect/")
        search = self.page.locator(".site-header").get_by_role("link", name="Search", exact=True)
        expect(search).to_have_attribute("title", "Search")
        self.page.set_viewport_size({"width":390,"height":844})
        menu = self.page.get_by_role("button", name="Menu", exact=True)
        expect(menu).to_have_attribute("title", "Menu")
        # Await the real media-query change handler after resizing from desktop.
        expect(menu).to_have_attribute("aria-expanded", "false")
        menu.focus();self.page.keyboard.press("Enter")
        expect(menu).to_have_attribute("aria-expanded", "true")
        for label in ["Home", "Work", "Research", "Experience", "About", "Connect"]:
            expect(self.page.get_by_role("navigation", name="Main navigation").get_by_role("link", name=label, exact=True)).to_be_visible()
        for platform in ["LinkedIn", "GitHub"]:
            expect(self.page.locator("main").get_by_role("link", name=f"{platform} profile of Naren Srini")).to_have_attribute("title", f"{platform} profile")

    def test_keyboard_history_hash_interruption_reduced_motion_and_no_js(self):
        self.page.add_init_script(PROBE)
        self.page.goto(BASE + "/",wait_until="load")
        self.page.wait_for_function("window.__arrival?.sequence > 0")

        def wait_for_reveal_after(sequence):
            # URL/load readiness can precede pagereveal on a fresh document.
            # A global sequence also rejects stale BFCache probe state.
            self.page.wait_for_function(
                "previous => window.__arrival?.sequence > previous", arg=sequence)
            return self.page.evaluate("window.__arrival.sequence")

        sequence = self.page.evaluate("window.__arrival.sequence")
        link = self.page.locator("#primary-navigation a[href='/work/']")
        link.focus();self.page.keyboard.press("Enter")
        expect(self.page).to_have_url(BASE + "/work/")
        sequence = wait_for_reveal_after(sequence)
        self.assertTrue(self.page.evaluate("window.__arrival.native"))
        self.page.go_back(wait_until="load")
        expect(self.page).to_have_url(BASE + "/")
        sequence = wait_for_reveal_after(sequence)
        self.assertTrue(self.page.evaluate("window.__arrival.native"))
        self.assertNotEqual(self.page.locator("html").get_attribute("data-home-entry"), "first")
        self.page.go_forward(wait_until="load")
        expect(self.page).to_have_url(BASE + "/work/")
        sequence = wait_for_reveal_after(sequence)
        self.assertTrue(self.page.evaluate("window.__arrival.native"))
        self.page.evaluate("window.__arrival.hashMarker = true")
        self.page.locator(".skip-link").focus();self.page.keyboard.press("Enter")
        expect(self.page).to_have_url(BASE + "/work/#main")
        self.assertTrue(self.page.evaluate("window.__arrival.hashMarker"), "Hash navigation must not restart arrival")
        self.assertEqual(self.page.evaluate("window.__arrival.sequence"), sequence)
        self.page.locator("#primary-navigation a[href='/research/']").click()
        expect(self.page).to_have_url(BASE + "/research/")
        sequence = wait_for_reveal_after(sequence)
        self.page.go_back(wait_until="load")
        expect(self.page).to_have_url(BASE + "/work/#main")
        sequence = wait_for_reveal_after(sequence)
        self.page.emulate_media(reduced_motion="reduce")
        self.page.locator("#primary-navigation a[href='/about/']").click()
        expect(self.page).to_have_url(BASE + "/about/")
        wait_for_reveal_after(sequence)
        self.assertFalse(self.page.evaluate("window.__arrival.native"))
        self.assertEqual(self.page.evaluate("getComputedStyle(document.documentElement,'::view-transition-new(root)').animationName"),"none")
        with self.browser.new_context(java_script_enabled=False, viewport={"width":390,"height":844}) as context:
            page=context.new_page();page.goto(BASE+"/")
            expect(page.locator("main h1")).to_be_visible()
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Connect").click()
            expect(page.locator("main h1")).to_have_text("Connect")

if __name__ == "__main__": unittest.main(verbosity=2)
