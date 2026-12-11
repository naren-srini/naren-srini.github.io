"""Theme switch integration. Run with the isolated frontend-playwright Python.

BASE_URL defaults to the existing source preview; no server/build is started.
"""
import os
import tempfile
import subprocess
import json
import re
from pathlib import Path
import unittest
from playwright.sync_api import sync_playwright, expect

BASE_URL = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
EVIDENCE = Path(os.environ.get("THEME_EVIDENCE", str(Path(tempfile.gettempdir()) / "portfolio-theme-evidence")))
KEY = "naren-portfolio-theme"


class ThemeSwitchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True,
            ignore_default_args=["--disable-back-forward-cache"])

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1440, "height": 960}, color_scheme="light")
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(error.stack))

    def tearDown(self):
        self.context.close()

    def visit(self, path="/"):
        self.page.goto(BASE_URL + path)
        self.page.locator(".site-header[data-navigation-ready]").wait_for()
        return self.page.get_by_role("switch", name="Dark mode", exact=True)

    def assert_theme(self, theme):
        expect(self.page.locator("html")).to_have_attribute("data-theme", theme)
        switch = self.page.get_by_role("switch", name="Dark mode", exact=True)
        expect(switch).to_be_checked(checked=theme == "dark")

    def component_fixture(self):
        """Real static Astro component/styles/controller, without a running server.

        This isolated component check does not replace source-page integration.
        Node's installed type stripper compiles the actual TypeScript controller.
        """
        root = Path(__file__).resolve().parents[1]
        css = "\n".join((root / file).read_text() for file in [
            "src/styles/portfolio.css", "src/styles/navigation.css"])
        component = (root / "src/components/ThemeToggle.astro").read_text()
        script = subprocess.run(["node", "--disable-warning=ExperimentalWarning", "-e",
            "process.stdout.write(require('node:module').stripTypeScriptTypes(require('fs').readFileSync(0,'utf8')))"],
            input=(root / "src/scripts/portfolio-theme.ts").read_text(), text=True,
            capture_output=True, check=True).stdout
        html = (f"<!doctype html><html lang='en'><head><style>{css}</style></head>"
                f"<body><div style='display:flex;justify-content:flex-end;padding:24px'>{component}</div></body></html>")
        url = "http://theme.fixture.invalid/"
        self.page.route(url, lambda route: route.fulfill(status=200, content_type="text/html", body=html))
        self.page.goto(url)  # Fresh global scope and real, isolated native storage.
        self.page.unroute(url)
        self.page.add_script_tag(content=script)
        return self.page.get_by_role("switch", name="Dark mode", exact=True)

    def test_01_binary_switch_changes_theme(self):
        switch = self.visit()
        self.page.screenshot(path=str(EVIDENCE / "initial-ui.png"))
        expect(switch).to_have_count(1)
        expect(switch).to_be_visible()
        expect(self.page.locator("#theme-choice")).to_have_count(0)
        self.assert_theme("light")
        switch.click()
        self.assert_theme("dark")
        switch.click()
        self.assert_theme("light")
        self.assertEqual(self.errors, [])

    def test_02_pageshow_reconciles_changed_preferences(self):
        self.visit()
        self.page.evaluate("localStorage.setItem('naren-portfolio-theme', 'dark')")
        # A cached native document must resync from preferences changed elsewhere.
        self.page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted:true}))")
        self.assert_theme("dark")
        self.page.evaluate("localStorage.removeItem('naren-portfolio-theme')")
        self.page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted:true}))")
        self.assert_theme("light")
        self.page.emulate_media(color_scheme="dark")
        self.assert_theme("dark")

    def test_03_unavailable_storage_keeps_live_override_on_pageshow(self):
        self.context.add_init_script("""Object.defineProperty(window, 'localStorage', {
            get() { throw new Error('Storage blocked'); }
        });""")
        switch = self.visit()
        self.assert_theme("light")
        switch.focus()
        self.page.keyboard.press("Space")
        self.assert_theme("dark")
        self.page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted:true}))")
        self.assert_theme("dark")
        self.page.emulate_media(color_scheme="dark")
        self.page.emulate_media(color_scheme="light")
        self.assert_theme("dark")
        # Source-only Astro toolbar reads storage outside the application's guards.
        self.assertEqual([e for e in self.errors if "/astro/runtime/client/dev-toolbar/" not in e], [])

    def test_04_native_keyboard_override_persists_across_documents(self):
        switch = self.visit()
        switch.focus()
        self.page.keyboard.press("Space")
        self.assert_theme("dark")
        self.assertEqual(self.page.evaluate("localStorage.getItem('naren-portfolio-theme')"), "dark")
        self.page.emulate_media(color_scheme="dark")
        self.page.emulate_media(color_scheme="light")
        self.assert_theme("dark")
        self.page.evaluate("window.__themeDocument = true")
        self.page.get_by_role("navigation", name="Main navigation", exact=True).get_by_role("link", name="Work", exact=True).click()
        expect(self.page).to_have_url(BASE_URL + "/work/")
        self.assertIsNone(self.page.evaluate("window.__themeDocument"))
        self.assert_theme("dark")
        self.page.reload()
        self.assert_theme("dark")
        self.page.go_back(wait_until="commit")
        expect(self.page).to_have_url(BASE_URL + "/")
        self.assert_theme("dark")
        self.assertEqual(self.errors, [])

    def test_05_legacy_and_absent_preferences_follow_os_until_override(self):
        for stored in [None, "system", "light", "dark"]:
            with self.subTest(stored=stored):
                self.visit()
                self.page.evaluate("localStorage.clear()" if stored is None else
                    f"localStorage.setItem('{KEY}', '{stored}')")
                self.page.emulate_media(color_scheme="light")
                switch = self.visit()
                self.assert_theme("dark" if stored == "dark" else "light")
                self.page.emulate_media(color_scheme="dark")
                self.assert_theme("light" if stored == "light" else "dark")
                switch.click()
                self.assert_theme("dark" if stored == "light" else "light")
                self.assertIn(self.page.evaluate("localStorage.getItem('naren-portfolio-theme')"), ["light", "dark"])


    def test_06_cross_tab_changes_and_clear_restore_system_default(self):
        switch = self.visit()
        switch.click()
        self.assert_theme("dark")
        other = self.context.new_page()
        other.goto(BASE_URL + "/about/")
        other.evaluate("localStorage.setItem('naren-portfolio-theme', 'light')")
        self.assert_theme("light")
        other.evaluate("localStorage.setItem('naren-portfolio-theme', 'dark')")
        self.assert_theme("dark")
        other.evaluate("localStorage.clear()")
        self.assert_theme("light")
        self.page.emulate_media(color_scheme="dark")
        self.assert_theme("dark")

    def test_07_slider_affordance_and_phone_menu(self):
        switch = self.visit()
        hit = switch.bounding_box()
        self.assertGreaterEqual(hit["width"], 44)
        self.assertGreaterEqual(hit["height"], 44)
        track = self.page.locator(".theme-toggle-track")
        thumb = self.page.locator(".theme-toggle-thumb")
        expect(track).to_be_visible()
        expect(thumb.locator("svg")).to_have_count(2)
        expect(thumb.locator(".theme-sun")).to_be_visible()
        left = thumb.bounding_box()["x"]
        switch.focus()
        self.assertGreaterEqual(float(track.evaluate("e => parseFloat(getComputedStyle(e).outlineWidth)")), 2)
        expect(self.page.locator(".theme-toggle-tooltip")).to_be_visible()
        self.page.keyboard.press("Space")
        expect(thumb.locator(".theme-moon")).to_be_visible()
        expect(thumb.locator(".theme-sun")).not_to_be_visible()
        self.page.wait_for_function("document.querySelector('.theme-toggle-thumb').getBoundingClientRect().x > " + str(left + 15))
        self.page.set_viewport_size({"width": 390, "height": 844})
        menu = self.page.locator(".site-header").get_by_role("button", name="Menu", exact=True)
        expect(menu).to_be_visible()
        self.assertEqual(menu.inner_text().strip(), "")
        self.assertGreaterEqual(menu.bounding_box()["width"], 44)
        self.assertGreaterEqual(menu.bounding_box()["height"], 44)
        menu.click()
        expect(menu).to_have_attribute("aria-expanded", "true")
        expect(switch).to_be_visible()
        switch.focus()
        self.page.keyboard.press("Escape")
        expect(menu).to_have_attribute("aria-expanded", "false")
        expect(menu).to_be_focused()

    def test_07a_slider_source_contract(self):
        root = Path(__file__).resolve().parents[1]
        component = (root / "src/components/ThemeToggle.astro").read_text()
        self.assertIn('class="theme-toggle-track"', component)
        self.assertIn('class="theme-sun"', component)
        self.assertIn('class="theme-moon"', component)
        layout = (root / "src/layouts/PortfolioLayout.astro").read_text()
        self.assertNotIn('<span>Menu</span>', layout)
        self.assertIn('aria-label="Menu"', layout)


    def test_08_component_reduced_motion_settles_without_animation(self):
        self.page.emulate_media(reduced_motion="reduce")
        switch = self.component_fixture()
        switch.click()
        self.assert_theme("dark")
        duration = self.page.locator(".theme-toggle-thumb").evaluate("e => getComputedStyle(e).transitionDuration")
        self.assertTrue(all(float(t.strip().removesuffix('s')) == 0 for t in duration.split(',')), duration)

    def test_09_component_forced_colors_uses_visible_native_checkbox(self):
        self.page.emulate_media(forced_colors="active")
        switch = self.component_fixture()
        expect(switch).to_have_css("opacity", "1")
        expect(switch).to_have_css("appearance", "auto")
        expect(self.page.locator(".theme-toggle-track")).not_to_be_visible()
        switch.focus()
        self.page.keyboard.press("Space")
        self.assert_theme("dark")
        self.assertGreaterEqual(switch.bounding_box()["height"], 44)
        self.assertGreaterEqual(switch.bounding_box()["width"], 44)
        self.assertGreaterEqual(float(switch.evaluate("e => parseFloat(getComputedStyle(e).outlineWidth)")), 2)
        self.page.screenshot(path=str(EVIDENCE / "component-forced-colors.png"))


    @staticmethod
    def contrast(first, second):
        def luminance(rgb):
            channels = [float(v) / 255 for v in re.findall(r"[\d.]+", rgb)[:3]]
            linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
            return sum(c * weight for c, weight in zip(linear, [.2126, .7152, .0722]))
        values = sorted([luminance(first), luminance(second)])
        return (values[1] + .05) / (values[0] + .05)

    def assert_switch_geometry_and_contrast(self, switch):
        box = switch.bounding_box()
        self.assertGreaterEqual(box["width"], 44)
        self.assertGreaterEqual(box["height"], 44)
        self.assertGreaterEqual(box["x"], 0)
        self.assertLessEqual(box["x"] + box["width"], self.page.viewport_size["width"])
        colors = self.page.locator(".theme-toggle-track").evaluate("""e => {
            const track=getComputedStyle(e), thumb=getComputedStyle(e.firstElementChild),
                  root=getComputedStyle(document.body);
            return {boundary:track.borderTopColor, page:root.backgroundColor,
                thumb:thumb.backgroundColor, icon:thumb.color};
        }""")
        self.assertGreaterEqual(self.contrast(colors["boundary"], colors["page"]), 3, colors)
        self.assertGreaterEqual(self.contrast(colors["icon"], colors["thumb"]), 3, colors)
        return colors

    def test_10_component_contrast_and_real_browser_font_preferences(self):
        rows = []
        for width in [1440, 390, 320]:
            self.page.set_viewport_size({"width": width, "height": 960})
            for size in [16, 24, 32]:
                session = self.context.new_cdp_session(self.page)
                session.send("Page.enable")
                session.send("Page.setFontSizes", {"fontSizes": {"standard": size, "fixed": size}})
                self.page.emulate_media(reduced_motion="reduce")
                switch = self.component_fixture()
                actual = self.page.locator("html").evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
                self.assertEqual(actual, size)
                for theme in ["light", "dark"]:
                    switch.set_checked(theme == "dark")
                    self.assert_theme(theme)
                    colors = self.assert_switch_geometry_and_contrast(switch)
                    rows.append({"width": width, "browser_font": size, "theme": theme, "colors": colors})
                    if (width, size, theme) in [(1440, 24, "light"), (390, 32, "dark"), (320, 32, "light")]:
                        switch.focus()
                        self.page.screenshot(path=str(EVIDENCE / f"component-{width}-font{size}-{theme}.png"))
                session.detach()
        (EVIDENCE / "component-matrix.json").write_text(json.dumps(rows, indent=2))

    def test_11_source_responsive_and_real_browser_font_preferences(self):
        rows = []
        for width in [1440, 390, 320]:
            self.page.set_viewport_size({"width": width, "height": 960})
            for size in [16, 24, 32]:
                session = self.context.new_cdp_session(self.page)
                session.send("Page.enable")
                session.send("Page.setFontSizes", {"fontSizes": {"standard": size, "fixed": size}})
                self.page.emulate_media(reduced_motion="reduce")
                switch = self.visit()
                self.page.evaluate("document.fonts.ready")
                self.assertEqual(self.page.locator("html").evaluate("e => parseFloat(getComputedStyle(e).fontSize)"), size)
                if width <= 760:
                    self.page.locator(".site-header").get_by_role("button", name="Menu", exact=True).click()
                for theme in ["light", "dark"]:
                    switch.set_checked(theme == "dark")
                    self.assert_theme(theme)
                    colors = self.assert_switch_geometry_and_contrast(switch)
                    overflow = self.page.evaluate("document.documentElement.scrollWidth - innerWidth")
                    self.assertLessEqual(overflow, 1, (width, size, theme, overflow))
                    rows.append({"width": width, "browser_font": size, "theme": theme, "overflow": overflow, "colors": colors})
                    if (width, size, theme) in [(1440, 24, "light"), (390, 32, "dark"), (320, 32, "light")]:
                        self.page.screenshot(path=str(EVIDENCE / f"source-{width}-font{size}-{theme}.png"))
                session.detach()
        (EVIDENCE / "source-matrix.json").write_text(json.dumps(rows, indent=2))


    def test_12_no_javascript_has_native_phone_links_and_no_fake_switch(self):
        with self.browser.new_context(java_script_enabled=False,
                viewport={"width": 320, "height": 960}, color_scheme="dark") as context:
            page = context.new_page()
            page.goto(BASE_URL + "/")
            expect(page.locator(".theme-toggle")).to_be_hidden()
            expect(page.locator(".site-header .menu-toggle")).to_be_hidden()
            links = page.get_by_role("navigation", name="Main navigation", exact=True).get_by_role("link")
            self.assertEqual(links.count(), 6)
            for link in links.all():
                expect(link).to_be_visible()
            self.assertEqual(page.locator(".site-header").evaluate("e => getComputedStyle(e).position"), "static")

    def test_13_component_failed_writes_keep_live_override_on_pageshow(self):
        self.context.add_init_script("Storage.prototype.setItem = () => { throw new Error('Storage full'); }")
        switch = self.component_fixture()
        switch.click()
        self.assert_theme("dark")
        self.page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted:true}))")
        self.assert_theme("dark")


if __name__ == "__main__":
    unittest.main(verbosity=2)
