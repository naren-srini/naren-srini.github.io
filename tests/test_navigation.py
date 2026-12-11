"""Conventional multi-page navigation regression tests (real Chromium)."""
import os
import unittest
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4324").rstrip("/")
ROOT = Path(__file__).resolve().parents[1]
PRIMARY = [
    {"label": "Home", "href": "/"},
    {"label": "Work", "href": "/work/"},
    {"label": "Research", "href": "/research/"},
    {"label": "Experience", "href": "/experience/"},
    {"label": "About", "href": "/about/"},
    {"label": "Connect", "href": "/connect/"},
]
EXISTING_ROUTES = [
    "/", "/work/", "/research/", "/experience/", "/about/", "/projects/",
    "/community/", "/credentials/", "/story/", "/work/evaluation-observability/",
    "/research/safety-signals/", "/search/", "/connect/", "/work/agentic-systems/",
    "/work/research-to-production/", "/work/products/advisor-underwriting/",
    "/work/products/group-benefits/", "/work/products/voice-bot/",
]


def links(locator):
    return locator.get_by_role("link").evaluate_all(
        "els => els.map(a => ({label: a.textContent.trim(), href: a.getAttribute('href')}))"
    )


class NavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1440, "height": 960})
        self.page = self.context.new_page()
        self.page.set_default_timeout(4000)
        self.errors = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))

    def tearDown(self):
        self.context.close()

    def visit(self, path):
        response = self.page.goto(BASE + path, wait_until="networkidle")
        self.assertEqual(response.status, 200, path)

    def test_primary_navigation_is_identical_ordered_and_separate_from_utilities(self):
        for path in EXISTING_ROUTES:
            with self.subTest(path=path):
                self.visit(path)
                primary = self.page.get_by_role("navigation", name="Main navigation", exact=True)
                self.assertEqual(links(primary), PRIMARY)
                for link in primary.get_by_role("link").all():
                    expect(link).to_be_visible()
                expect(self.page.locator(".wordmark")).to_have_attribute("href", "/")
                search = self.page.locator(".site-header").get_by_role("link", name="Search", exact=True)
                expect(search).to_have_attribute("href", "/search/")
                self.assertEqual(primary.get_by_role("link", name="Search", exact=True).count(), 0)
                expect(self.page.get_by_role("switch", name="Dark mode", exact=True)).to_be_visible()
                footer = self.page.get_by_role("navigation", name="Footer navigation", exact=True)
                self.assertEqual(links(footer), PRIMARY)
                self.assertEqual(self.page.locator("footer a[href='/story/']").count(), 0)
        self.assertEqual(self.errors, [])

    def test_active_parent_breadcrumbs_and_contextual_navigation_follow_hierarchy(self):
        cases = [
            ("/", "Home", [], None),
            ("/work/", "Work", ["Home", "Work"], "Work"),
            ("/projects/", "Work", ["Home", "Work", "Project archive"], "Work"),
            ("/work/agentic-systems/", "Work", ["Home", "Work", "Agentic systems"], "Work"),
            ("/work/evaluation-observability/", "Work", ["Home", "Work", "Evaluation & observability"], "Work"),
            ("/work/research-to-production/", "Work", ["Home", "Work", "Research to production"], "Work"),
            ("/work/products/advisor-underwriting/", "Work", ["Home", "Work", "Manulife Advisor AI Underwriting Assistant"], "Work"),
            ("/work/products/group-benefits/", "Work", ["Home", "Work", "Group Benefits Knowedgebot"], "Work"),
            ("/work/products/voice-bot/", "Work", ["Home", "Work", "VOICE Bot"], "Work"),
            ("/research/", "Research", ["Home", "Research"], None),
            ("/research/safety-signals/", "Research", ["Home", "Research", "From safety signals to product decisions"], None),
            ("/experience/", "Experience", ["Home", "Experience"], None),
            ("/about/", "About", ["Home", "About"], "About"),
            ("/story/", "About", ["Home", "About"], "About"),
            ("/community/", "About", ["Home", "About", "Community"], "About"),
            ("/credentials/", "About", ["Home", "About", "Learning & credentials"], "About"),
            ("/search/", None, ["Home", "Search"], None),
        ]
        expected_context = {
            "Work": [{"label": "Selected work", "href": "/work/"}, {"label": "Project archive", "href": "/projects/"}],
            "About": [{"label": "About", "href": "/about/"}, {"label": "Community", "href": "/community/"}, {"label": "Learning & credentials", "href": "/credentials/"}],
        }
        for path, parent, crumbs, section in cases:
            with self.subTest(path=path):
                self.visit(path)
                active = self.page.locator("#primary-navigation [aria-current]")
                if parent:
                    expect(active).to_have_count(1)
                    expect(active).to_have_text(parent)
                    self.assertIn(active.get_attribute("aria-current"), ["page", "location"])
                else:
                    expect(active).to_have_count(0)
                breadcrumb = self.page.get_by_role("navigation", name="Breadcrumb", exact=True)
                if not crumbs:
                    expect(breadcrumb).to_have_count(0)
                else:
                    expect(breadcrumb.locator("ol > li")).to_have_text(crumbs)
                    expect(breadcrumb.locator("[aria-current='page']")).to_have_text(crumbs[-1])
                    ancestor_links = breadcrumb.get_by_role("link")
                    self.assertEqual(ancestor_links.count(), len(crumbs) - 1)
                    expect(ancestor_links.first).to_have_attribute("href", "/")
                    if len(crumbs) > 2:
                        expected_href = next(item["href"] for item in PRIMARY if item["label"] == parent)
                        expect(ancestor_links.nth(1)).to_have_attribute("href", expected_href)
                for name in ["Work", "About"]:
                    context = self.page.get_by_role("navigation", name=name + " navigation", exact=True)
                    if name == section:
                        self.assertEqual(links(context), expected_context[name])
                    else:
                        expect(context).to_have_count(0)
        self.assertEqual(self.errors, [])

    def test_phone_menu_disclosure_keyboard_link_selection_and_resize_recovery(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.visit("/")
        button = self.page.locator(".site-header").get_by_role("button", name="Menu", exact=True)
        expect(button).to_be_visible()
        expect(button).to_have_attribute("aria-expanded", "false")
        controlled = self.page.locator("#" + button.get_attribute("aria-controls"))
        expect(controlled).not_to_be_visible()
        self.assertEqual(button.locator("svg").count(), 1)
        button.focus()
        self.page.keyboard.press("Enter")
        expect(button).to_have_attribute("aria-expanded", "true")
        expect(controlled).to_be_visible()
        self.assertEqual(links(self.page.locator("#primary-navigation")), PRIMARY)
        expect(self.page.locator(".search-utility")).to_have_text("Search")
        self.page.keyboard.press("Tab")
        expect(self.page.locator("#primary-navigation a").first).to_be_focused()
        self.page.keyboard.press("Escape")
        expect(button).to_have_attribute("aria-expanded", "false")
        expect(button).to_be_focused()
        self.page.keyboard.press("Space")
        expect(controlled).to_be_visible()
        self.page.evaluate("""() => window.addEventListener('click', () => {
            queueMicrotask(() => sessionStorage.setItem('navigation-state-at-selection', document.querySelector('[aria-controls=site-navigation]').getAttribute('aria-expanded')));
        })""")
        self.page.locator("#primary-navigation").get_by_role("link", name="Work", exact=True).click()
        self.page.wait_for_url(BASE + "/work/")
        expect(button).to_have_attribute("aria-expanded", "false")
        self.assertEqual(self.page.evaluate("sessionStorage.getItem('navigation-state-at-selection')"), "false")
        for width in [320, 390, 760]:
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 844})
                button.click()
                expect(controlled).to_be_visible()
                self.assertEqual(links(self.page.locator("#primary-navigation")), PRIMARY)
                self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                button.click()
                expect(controlled).not_to_be_visible()
        for width in [768, 1024, 1440]:
            self.page.set_viewport_size({"width": width, "height": 960})
            expect(button).not_to_be_visible()
            expect(controlled).to_be_visible()
            for link in self.page.locator("#primary-navigation a").all():
                expect(link).to_be_visible()
        self.page.locator("#primary-navigation a").first.focus()
        self.page.set_viewport_size({"width": 390, "height": 844})
        expect(button).to_be_focused()
        expect(controlled).not_to_be_visible()
        self.page.set_viewport_size({"width": 1440, "height": 960})
        expect(controlled).to_be_visible()
        self.assertEqual(self.errors, [])

    def test_header_stays_solid_full_width_after_real_scroll_and_hash_targets_clear_it(self):
        for width, max_height in [(390, 80), (768, 132), (1440, 80)]:
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 960})
                self.visit("/experience/")
                header = self.page.locator(".site-header")
                before = header.bounding_box()
                self.assertEqual(before["x"], 0)
                self.assertEqual(before["width"], width)
                self.assertLessEqual(before["height"], max_height)
                self.page.mouse.wheel(0, 1000)
                self.page.wait_for_function("scrollY > 500")
                bounds = header.bounding_box()
                self.assertAlmostEqual(bounds["y"], 0, delta=1)
                styles = header.evaluate("e => {let s=getComputedStyle(e); return {position:s.position, background:s.backgroundColor, blur:s.backdropFilter}}")
                self.assertEqual(styles["position"], "sticky")
                self.assertNotIn(styles["background"], ["transparent", "rgba(0, 0, 0, 0)"])
                self.assertEqual(styles["blur"], "none")
                padding = self.page.locator("html").evaluate("e => parseFloat(getComputedStyle(e).scrollPaddingTop)")
                self.assertGreaterEqual(padding, bounds["height"] + 8)
                target = self.page.locator("main [id]").first
                target_id = target.get_attribute("id")
                self.page.evaluate("id => {location.hash=id}", target_id)
                self.page.wait_for_function("id => {let e=document.getElementById(id);let expected=parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)+parseFloat(getComputedStyle(e).scrollMarginTop);return Math.abs(e.getBoundingClientRect().top-expected)<2}", arg=target_id)
                self.assertGreaterEqual(target.bounding_box()["y"], header.bounding_box()["height"])
        self.assertEqual(self.errors, [])

    def test_phone_primary_links_remain_readable_and_navigable_without_javascript(self):
        context = self.browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
        try:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            primary = page.get_by_role("navigation", name="Main navigation", exact=True)
            self.assertEqual(links(primary), PRIMARY)
            for link in primary.get_by_role("link").all():
                expect(link).to_be_visible()
            expect(page.locator(".site-header").get_by_role("button", name="Menu", exact=True)).not_to_be_visible()
            primary.get_by_role("link", name="Experience", exact=True).click()
            page.wait_for_url(BASE + "/experience/")
            expect(page.locator("main h1")).to_be_visible()
            expect(page.get_by_role("navigation", name="Breadcrumb").locator("li")).to_have_text(["Home", "Experience"])
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
        finally:
            context.close()

    def test_native_transitions_keep_the_masthead_steady_and_respect_reduced_motion(self):
        self.page.add_init_script("window.addEventListener('pagereveal', e => window.__nativePageTransition = Boolean(e.viewTransition))")
        for reduced, navigation, scroll in [("no-preference", "auto", "smooth"), ("reduce", "none", "auto")]:
            with self.subTest(reduced=reduced):
                self.page.emulate_media(reduced_motion=reduced)
                self.visit("/")
                rules = self.page.evaluate("""() => {
                    const found=[];
                    function walk(rules) { for (const rule of rules) {
                        if (rule instanceof CSSMediaRule && !matchMedia(rule.conditionText).matches) continue;
                        if (rule.cssText.startsWith('@view-transition')) found.push(rule.cssText);
                        if (rule.cssRules) walk(rule.cssRules);
                    }}
                    for (const sheet of document.styleSheets) {try {walk(sheet.cssRules)} catch {}}
                    return found;
                }""")
                self.assertTrue(rules, "No browser-native cross-document transition opt-in")
                self.assertIn("navigation: " + navigation, rules[-1])
                self.assertEqual(self.page.locator("html").evaluate("e => getComputedStyle(e).scrollBehavior"), scroll)
                self.assertEqual(self.page.locator("html").evaluate("e => getComputedStyle(e).viewTransitionName"), "root")
                self.assertEqual(self.page.locator(".site-header").evaluate("e => getComputedStyle(e).viewTransitionName"), "portfolio-masthead")
                self.assertEqual(self.page.locator("main").evaluate("e => getComputedStyle(e).viewTransitionName"), "none")
                duration = self.page.evaluate("getComputedStyle(document.documentElement,'::view-transition-new(root)').animationDuration")
                if reduced == "no-preference":
                    self.assertGreaterEqual(float(duration.rstrip("s")), 0.16)
                    self.assertLessEqual(float(duration.rstrip("s")), 0.28)
                else:
                    animation = self.page.evaluate("getComputedStyle(document.documentElement,'::view-transition-new(root)').animationName")
                    self.assertEqual(animation, "none")
                self.page.evaluate("window.__documentMarker='old-document'")
                self.page.locator("#primary-navigation").get_by_role("link", name="Experience", exact=True).click()
                self.page.wait_for_url(BASE + "/experience/")
                expect(self.page.locator("main h1")).to_be_visible()
                self.assertIsNone(self.page.evaluate("window.__documentMarker ?? null"), "Navigation must load a real document, not ClientRouter")
                self.assertEqual(self.page.evaluate("window.__nativePageTransition"), reduced == "no-preference")
                self.page.get_by_role("switch", name="Dark mode", exact=True).check()
                expect(self.page.locator("html")).to_have_attribute("data-theme", "dark")
        self.assertNotIn("ClientRouter", (ROOT / "src/layouts/PortfolioLayout.astro").read_text())
        self.assertEqual(self.errors, [])

    def test_connect_is_a_real_static_page_with_only_public_profile_channels(self):
        self.visit("/connect/")
        expect(self.page.locator("main h1")).to_have_text("Connect")
        expect(self.page.locator("#primary-navigation [aria-current]")).to_have_text("Connect")
        expect(self.page.get_by_role("navigation", name="Breadcrumb").locator("li")).to_have_text(["Home", "Connect"])
        main = self.page.locator("main")
        public_links = main.locator("a[href^='https:']")
        self.assertEqual(public_links.evaluate_all("els=>els.map(a=>a.getAttribute('href'))"), [
            "https://www.linkedin.com/in/snarayanan-dev/", "https://github.com/naren-srini",
        ])
        self.assertEqual(main.locator("form,input,textarea,a[href^='mailto:']").count(), 0)
        expect(self.page.locator("link[rel='canonical']")).to_have_attribute("href", "https://naren-srini.github.io/connect/")
        context = self.browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
        try:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            page.locator("#primary-navigation").get_by_role("link", name="Connect", exact=True).click()
            expect(page.locator("main h1")).to_have_text("Connect")
            expect(page.locator("main").get_by_role("link", name="LinkedIn profile of Naren Srini", exact=True)).to_be_visible()
            expect(page.locator("main").get_by_role("link", name="GitHub profile of Naren Srini", exact=True)).to_be_visible()
        finally:
            context.close()
        self.assertEqual(self.errors, [])

    def test_shared_shell_reflows_in_both_themes_with_reachable_phone_utilities(self):
        paths = ["/", "/projects/", "/work/products/advisor-underwriting/", "/research/safety-signals/", "/about/", "/connect/"]
        for theme in ["light", "dark"]:
            context = self.browser.new_context(color_scheme=theme, reduced_motion="reduce")
            page = context.new_page()
            try:
                for width in [320, 390, 768, 1024, 1440]:
                    page.set_viewport_size({"width": width, "height": 960})
                    for path in paths:
                        with self.subTest(theme=theme, width=width, path=path):
                            page.goto(BASE + path, wait_until="networkidle")
                            expect(page.locator("html")).to_have_attribute("data-theme", theme)
                            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                            header = page.locator(".site-header")
                            self.assertEqual(header.bounding_box()["width"], width)
                            if width <= 760:
                                header.get_by_role("button", name="Menu", exact=True).click()
                            for link in header.locator("#primary-navigation a").all():
                                expect(link).to_be_visible()
                                self.assertGreaterEqual(link.bounding_box()["height"], 44)
                            expect(header.get_by_role("switch", name="Dark mode", exact=True)).to_be_visible()
                            if path != "/":
                                breadcrumb = page.get_by_role("navigation", name="Breadcrumb")
                                bounds = breadcrumb.bounding_box()
                                self.assertLessEqual(bounds["x"] + bounds["width"], width)
                page.set_viewport_size({"width": 667, "height": 320})
                page.goto(BASE + "/connect/", wait_until="networkidle")
                header = page.locator(".site-header")
                header.get_by_role("button", name="Menu", exact=True).click()
                appearance = header.get_by_role("switch", name="Dark mode", exact=True)
                appearance.scroll_into_view_if_needed()
                self.assertLessEqual(appearance.bounding_box()["y"] + appearance.bounding_box()["height"], 320)
                appearance.set_checked(theme == "light")
                expect(page.locator("html")).to_have_attribute("data-theme", "dark" if theme == "light" else "light")
            finally:
                context.close()

    def test_escape_closes_phone_menu_even_after_focus_leaves_header(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.visit("/work/")
        button = self.page.locator(".site-header").get_by_role("button", name="Menu", exact=True)
        button.click()
        self.page.get_by_role("navigation", name="Breadcrumb").get_by_role("link", name="Home", exact=True).focus()
        self.page.keyboard.press("Escape")
        expect(button).to_have_attribute("aria-expanded", "false")
        expect(button).to_be_focused()
        expect(self.page.locator("#site-navigation")).not_to_be_visible()


if __name__ == "__main__":
    unittest.main(verbosity=2)
