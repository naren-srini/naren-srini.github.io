"""Discovery-policy regressions against the production preview and its sitemap.

Run with ~/.hermes/tools/frontend-playwright/bin/python; PORTFOLIO_URL selects
an existing production preview (defaults to http://127.0.0.1:4325).
"""
import os
import unittest
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
PUBLIC = "https://naren-srini.github.io"
SITEMAP_NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
CONTENT_PATHS = {
    "/", "/work/", "/research/", "/experience/", "/about/", "/connect/",
    "/projects/", "/community/", "/credentials/", "/research/safety-signals/",
    "/work/agentic-systems/", "/work/evaluation-observability/",
    "/work/research-to-production/", "/work/products/advisor-underwriting/",
    "/work/products/group-benefits/", "/work/products/voice-bot/",
}


class DiscoveryPolicyTests(unittest.TestCase):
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
        self.page.set_default_timeout(5000)

    def tearDown(self):
        self.context.close()

    def sitemap_urls(self):
        """Follow the generated sitemap index locally, never the public host."""
        pending = ["/sitemap-index.xml"]
        visited = set()
        urls = []
        while pending:
            path = pending.pop()
            self.assertNotIn(path, visited, "Repeated sitemap document")
            visited.add(path)
            response = self.context.request.get(BASE + path)
            self.assertEqual(response.status, 200, path)
            root = ET.fromstring(response.text())
            self.assertIn(root.tag, {
                "{" + SITEMAP_NS["sm"] + "}sitemapindex",
                "{" + SITEMAP_NS["sm"] + "}urlset",
            })
            locations = [node.text or "" for node in root.findall(".//sm:loc", SITEMAP_NS)]
            self.assertTrue(locations, path)
            for url in locations:
                self.assertEqual(
                    (urlsplit(url).scheme, urlsplit(url).netloc),
                    ("https", "naren-srini.github.io"),
                )
            if root.tag.endswith("sitemapindex"):
                pending.extend(urlsplit(url).path for url in locations)
            else:
                urls.extend(locations)
        self.assertEqual(len(urls), len(set(urls)), "Duplicate sitemap URLs")
        return urls

    def robots_tokens(self):
        directives = self.page.locator('head meta[name="robots" i]').evaluate_all(
            r"metas => metas.flatMap(meta => meta.content.toLowerCase().split(/[\s,]+/))"
        )
        return set(directives)

    def test_search_utility_explicitly_requests_noindex(self):
        response = self.page.goto(BASE + "/search/", wait_until="load")
        self.assertEqual(response.status, 200)
        self.assertIn("noindex", self.robots_tokens())
        expect(self.page.locator("main[data-pagefind-ignore]")).to_have_count(1)
        expect(self.page.locator("[data-pagefind-body]")).to_have_count(0)

    def test_not_found_utility_explicitly_requests_noindex(self):
        for path, status in [("/404.html", 200), ("/discovery-policy/missing/", 404)]:
            with self.subTest(path=path):
                response = self.page.goto(BASE + path, wait_until="load")
                self.assertEqual(response.status, status)
                expect(self.page.locator("main h1")).to_have_text("Page not found")
                self.assertIn("noindex", self.robots_tokens())
                expect(self.page.locator("main[data-pagefind-ignore]")).to_have_count(1)
                expect(self.page.locator("[data-pagefind-body]")).to_have_count(0)

    def test_real_content_remains_indexable(self):
        for path in sorted(CONTENT_PATHS):
            with self.subTest(path=path):
                response = self.page.goto(BASE + path, wait_until="load")
                self.assertEqual(response.status, 200)
                self.assertFalse(self.robots_tokens() & {"noindex", "none"})
                self.assertNotRegex(
                    response.headers.get("x-robots-tag", "").lower(), r"\b(noindex|none)\b"
                )
                expect(self.page.locator("main[data-pagefind-body]")).to_have_count(1)

    def test_legacy_story_is_readable_without_javascript_and_consolidates_by_canonical(self):
        self.context.close()
        self.context = self.browser.new_context(java_script_enabled=False)
        self.page = self.context.new_page()
        response = self.page.goto(BASE + "/story/", wait_until="load")
        self.assertEqual(response.status, 200)
        expect(self.page.locator('head link[rel="canonical"]')).to_have_attribute(
            "href", PUBLIC + "/about/"
        )
        expect(self.page.locator('head meta[property="og:url"]')).to_have_attribute(
            "content", PUBLIC + "/about/"
        )
        self.assertFalse(self.robots_tokens() & {"noindex", "none"})
        self.assertNotRegex(
            response.headers.get("x-robots-tag", "").lower(), r"\b(noindex|none)\b"
        )
        expect(self.page.locator("main h1")).to_have_text("About me")
        expect(self.page.locator("article[data-product-contribution]")).to_have_count(0)
        self.page.get_by_text('Product contribution links', exact=True).click()
        expect(self.page.locator('.story-legacy-links a[href^="/work/products/"]')).to_have_count(3)
        expect(self.page.locator("main[data-pagefind-ignore]")).to_have_count(1)
        expect(self.page.locator("[data-pagefind-body]")).to_have_count(0)

    def test_sitemap_only_advertises_self_canonical_content(self):
        urls = self.sitemap_urls()
        paths = {urlsplit(url).path for url in urls}
        self.assertFalse(
            paths & {"/search/", "/story/", "/404/", "/404.html"},
            "Utilities and the legacy alias must not be advertised in the sitemap",
        )
        self.assertEqual(paths, CONTENT_PATHS)
        for url in urls:
            with self.subTest(url=url):
                response = self.page.goto(BASE + urlsplit(url).path, wait_until="load")
                self.assertEqual(response.status, 200)
                canonical = self.page.locator('head link[rel="canonical"]')
                expect(canonical).to_have_count(1)
                expect(canonical).to_have_attribute("href", url)


if __name__ == "__main__":
    unittest.main(verbosity=2)
