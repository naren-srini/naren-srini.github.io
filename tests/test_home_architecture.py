"""Approved content ownership: concise Home, deeper records on their own pages."""
from pathlib import Path
import hashlib
import json
import os
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

class HomeArchitectureSourceTests(unittest.TestCase):
    def test_home_routes_deep_content_to_its_owners(self):
        source = (ROOT / 'src/pages/index.astro').read_text()
        self.assertNotIn('<DeliveryJourney', source, 'The full delivery journey belongs on About')
        self.assertNotIn('<ResearchFeature', source, 'The interactive research demonstration belongs on Research')
        self.assertNotIn('Operating at the intersection', source, 'The approved full bio belongs on About')
        self.assertIn('id="research-feature"', source, 'Preserve the old research-feature fragment')
        self.assertIn('href="/research/safety-signals/"', source)
        self.assertIn('href="/about/#practice"', source)

    def test_protected_source_records_are_byte_preserved(self):
        fixture = json.loads((ROOT / 'tests/fixtures/architecture-preserved.json').read_text())
        self.assertEqual(len(fixture['sha256']), 5)
        for path, digest in fixture['sha256'].items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)


class HomeArchitectureBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel='chrome', headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_home_is_a_concise_entrance_and_about_owns_the_exact_bio(self):
        from playwright.sync_api import expect
        base = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4325').rstrip('/')
        expected = json.loads((ROOT / 'tests/fixtures/homepage-bio.json').read_text())['paragraphs']
        with self.browser.new_context(reduced_motion='reduce') as context:
            page = context.new_page()
            page.goto(base + '/')
            main = page.locator('main')
            expect(main.locator('.product-bio,[data-approved-bio],[data-delivery-journey],[data-research-explorer],[data-comparison-controls]')).to_have_count(0)
            expect(main.locator('[data-product-preview]')).to_have_count(3)
            expect(main.locator('#research-feature')).to_contain_text('Submission')
            page.get_by_role('link', name='About me', exact=True).click()
            expect(page).to_have_url(base + '/about/')
            expect(page.locator('[data-approved-bio] > p')).to_have_text(expected)

    def test_legacy_delivery_links_reach_real_about_stages_without_javascript(self):
        from playwright.sync_api import expect
        base = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4325').rstrip('/')
        with self.browser.new_context(java_script_enabled=False) as context:
            page = context.new_page()
            page.goto(base + '/#delivery-discover')
            expect(page.locator('#delivery-discover')).to_be_visible()
            page.locator('#delivery-discover').click()
            expect(page).to_have_url(base + '/about/#delivery-discover')
            expect(page.locator('[data-delivery-stage="discover"]')).to_be_visible()
            expect(page.locator('[data-delivery-stage]')).to_have_count(7)

    def test_home_teaser_leads_to_the_only_interactive_research_owner(self):
        from playwright.sync_api import expect
        base = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4325').rstrip('/')
        with self.browser.new_context(reduced_motion='reduce') as context:
            page = context.new_page()
            page.goto(base + '/')
            page.get_by_role('link', name='Explore the research', exact=True).click()
            expect(page).to_have_url(base + '/research/safety-signals/')
            explorer = page.locator('[data-research-explorer]')
            expect(explorer).to_have_count(1)
            expect(explorer).to_contain_text('synthetic')
            explorer.get_by_role('radio', name='Boundary case', exact=True).check()
            explorer.get_by_role('radio', name='High-stakes assistant', exact=True).check()
            expect(explorer.locator('[data-lab-action]')).to_contain_text('Safety')

    def test_product_overviews_do_not_refer_to_removed_role_context(self):
        base = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4325').rstrip('/')
        with self.browser.new_context() as context:
            page = context.new_page()
            for slug in ['advisor-underwriting', 'group-benefits', 'voice-bot']:
                page.goto(base + '/work/products/' + slug + '/')
                text = page.locator('main').inner_text()
                self.assertNotIn('role responsibilities above', text)
                self.assertIn('not included' if slug != 'group-benefits' else 'not disclosed', text)

    def test_old_about_product_and_career_fragments_link_to_canonical_records(self):
        from playwright.sync_api import expect
        base = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4325').rstrip('/')
        with self.browser.new_context(java_script_enabled=False) as context:
            page = context.new_page()
            page.goto(base + '/about/')
            for slug in ['advisor-underwriting', 'group-benefits', 'voice-bot']:
                expect(page.locator('#' + slug)).to_have_attribute('href', '/work/products/' + slug + '/')
                expect(page.locator('#' + slug + '-title')).to_have_count(1)
            for suffix in ['physical', 'customer', 'integration', 'industrial', 'research']:
                expect(page.locator('#story-' + suffix + '-title')).to_have_attribute('href', re.compile(r'^/experience/#'))
            expect(page.locator('#story-handover-title')).to_have_count(1)

    def test_changed_routes_are_readable_in_both_themes_at_phone_and_desktop(self):
        from playwright.sync_api import expect
        base = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4325').rstrip('/')
        for width, theme in [(390, 'dark'), (1440, 'light')]:
            with self.subTest(width=width, theme=theme), self.browser.new_context(viewport={'width': width, 'height': 900}, color_scheme=theme, reduced_motion='reduce') as context:
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                for path in ['/', '/about/', '/work/', '/research/', '/research/safety-signals/', '/connect/']:
                    response = page.goto(base + path)
                    self.assertEqual(response.status, 200)
                    expect(page.locator('main h1')).to_have_count(1)
                    self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), path)
                self.assertEqual(errors, [])

if __name__ == '__main__':
    unittest.main()
