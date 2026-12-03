import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4321')

class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel='chrome', headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 1000})
        self.page = self.context.new_page()
        self.errors = []
        self.page.on('pageerror', lambda error: self.errors.append(str(error)))

    def tearDown(self):
        self.context.close()

    def test_tablet_role_context_has_room_for_intentional_wrapping(self):
        self.page.set_viewport_size({'width': 756, 'height': 900})
        self.page.goto(BASE, wait_until='networkidle')
        bounds = self.page.locator('.role-line').bounding_box()
        self.assertGreaterEqual(bounds['width'], 230)

    def test_work_metadata_keeps_labels_and_values_in_groups(self):
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.page.goto(BASE + '/work/evaluation-observability/', wait_until='networkidle')
        groups = self.page.locator('.reading-meta dl > div')
        expect(groups).to_have_count(3)
        for group in groups.all():
            expect(group.locator('dt')).to_have_count(1)
            expect(group.locator('dd')).to_have_count(1)

    def test_mobile_figure_labels_keep_a_readable_rendered_size(self):
        for width in [320, 390]:
            self.page.set_viewport_size({'width': width, 'height': 844})
            self.page.goto(BASE, wait_until='networkidle')
            sizes = self.page.evaluate("Array.from(document.querySelectorAll('.practice-map text')).map(el => parseFloat(getComputedStyle(el).fontSize) * el.getScreenCTM().a)")
            self.assertGreaterEqual(min(sizes), 12)
            self.assertGreaterEqual(self.page.locator('.plate-heading').evaluate('el => parseFloat(getComputedStyle(el).fontSize)'), 12)

    def test_primary_work_action_is_visible_in_the_mobile_opening(self):
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.page.goto(BASE, wait_until='networkidle')
        action = self.page.get_by_role('link', name='Explore selected work', exact=True)
        bounds = action.bounding_box()
        self.assertLessEqual(bounds['y'] + bounds['height'], 844)

    def test_mobile_layouts_and_reduced_motion_have_no_overflow(self):
        for width in [320, 390, 756, 1440]:
            self.page.set_viewport_size({'width': width, 'height': 900})
            self.page.emulate_media(reduced_motion='reduce')
            for path in ['/', '/work/', '/work/evaluation-observability/', '/about/', '/search/']:
                with self.subTest(width=width, path=path):
                    self.page.goto(BASE + path, wait_until='networkidle')
                    overflow = self.page.evaluate('document.documentElement.scrollWidth - innerWidth')
                    self.assertLessEqual(overflow, 1)
                    self.assertEqual(self.page.evaluate('getComputedStyle(document.documentElement).scrollBehavior'), 'auto')
        self.assertEqual(self.errors, [])

    def test_core_content_survives_without_javascript(self):
        context = self.browser.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 844})
        try:
            page = context.new_page()
            page.goto(BASE, wait_until='networkidle')
            expect(page.get_by_role('heading', name='From exploratory AI to dependable systems.')).to_be_visible()
            page.get_by_role('link', name='Explore selected work', exact=True).click()
            expect(page.get_by_role('heading', name='Selected work', exact=True)).to_be_visible()
            page.goto(BASE + '/work/evaluation-observability/', wait_until='networkidle')
            expect(page.get_by_role('heading', name='Evaluation & observability', exact=True).first).to_be_visible()
        finally:
            context.close()

    def test_search_handles_empty_and_no_match_queries(self):
        self.page.goto(BASE + '/search/', wait_until='networkidle')
        self.page.get_by_role('button', name='Search', exact=True).click()
        expect(self.page.locator('#search-status')).to_have_text('Enter a topic to begin.')
        self.page.get_by_label('Search public work', exact=True).fill('xyznoresult987')
        self.page.get_by_role('button', name='Search', exact=True).click()
        expect(self.page.locator('#search-status')).to_contain_text('No matches.')
        expect(self.page.locator('#search-results li')).to_have_count(0)

    def test_missing_route_offers_branded_recovery(self):
        response = self.page.goto(BASE + '/definitely-missing/', wait_until='networkidle')
        self.assertEqual(response.status, 404)
        expect(self.page.get_by_role('heading', name='This thread ends here.', exact=True)).to_be_visible()
        expect(self.page.get_by_role('link', name='Return to selected work', exact=True)).to_have_attribute('href', '/work/')

    def test_search_finds_a_public_work_summary(self):
        response = self.page.goto(BASE + '/search/', wait_until='networkidle')
        self.assertEqual(response.status, 200)
        self.page.get_by_label('Search public work', exact=True).fill('observability')
        self.page.get_by_role('button', name='Search', exact=True).click()
        result = self.page.locator('#search-results').get_by_role('link', name='Evaluation & observability', exact=True)
        expect(result).to_be_visible()
        result.click()
        expect(self.page.get_by_role('heading', name='Evaluation & observability', exact=True).first).to_be_visible()
        self.assertEqual(self.errors, [])

    def test_about_has_current_context_and_real_contact_links(self):
        response = self.page.goto(BASE + '/about/', wait_until='networkidle')
        self.assertEqual(response.status, 200)
        expect(self.page.get_by_role('heading', name='My practice', exact=True)).to_be_visible()
        expect(self.page.get_by_role('link', name='Connect on LinkedIn', exact=True)).to_have_attribute('href', 'https://www.linkedin.com/in/snarayanan-dev/')
        self.assertNotIn('Full Stack Developer | MERN Stack', self.page.locator('main').inner_text())

    def test_work_summaries_have_real_routes_and_public_sources(self):
        for slug, title in [('agentic-systems', 'Agentic systems'), ('evaluation-observability', 'Evaluation & observability'), ('research-to-production', 'Research to production')]:
            with self.subTest(slug=slug):
                response = self.page.goto(BASE + '/work/' + slug + '/', wait_until='networkidle')
                self.assertEqual(response.status, 200)
                expect(self.page.get_by_role('heading', name=title, exact=True).first).to_be_visible()
                expect(self.page.get_by_role('link', name='Public experience source', exact=True)).to_have_attribute('href', 'https://www.linkedin.com/in/snarayanan-dev/details/experience/')
                expected = {'agentic-systems': '20%', 'evaluation-observability': '30%', 'research-to-production': '$2 million'}
                self.assertIn(expected[slug], self.page.locator('main').inner_text())
        self.assertEqual(self.errors, [])

    def test_practice_figure_changes_focus_with_keyboard(self):
        self.page.goto(BASE, wait_until='networkidle')
        control = self.page.get_by_role('button', name='Evaluation and observability', exact=True)
        expect(control).to_be_visible()
        control.focus()
        self.page.keyboard.press('Enter')
        expect(control).to_have_attribute('aria-pressed', 'true')
        expect(self.page.locator('#focus-title')).to_have_text('Evaluation & observability')
        expect(self.page.get_by_role('link', name='Read this summary', exact=True)).to_have_attribute('href', '/work/evaluation-observability/')
        self.assertEqual(self.errors, [])

    def test_theme_respects_system_and_persists_explicit_override(self):
        self.page.emulate_media(color_scheme='dark')
        self.page.goto(BASE, wait_until='networkidle')
        expect(self.page.locator('html')).to_have_attribute('data-theme', 'dark')
        self.page.get_by_label('Color theme').select_option('light')
        expect(self.page.locator('html')).to_have_attribute('data-theme', 'light')
        self.page.reload(wait_until='networkidle')
        expect(self.page.get_by_label('Color theme')).to_have_value('light')
        expect(self.page.locator('html')).to_have_attribute('data-theme', 'light')
        self.page.get_by_label('Color theme').select_option('system')
        self.page.emulate_media(color_scheme='light')
        expect(self.page.locator('html')).to_have_attribute('data-theme', 'light')
        self.page.emulate_media(color_scheme='dark')
        expect(self.page.locator('html')).to_have_attribute('data-theme', 'dark')
        self.assertEqual(self.errors, [])

    def test_home_introduces_current_identity_and_links_real_work(self):
        response = self.page.goto(BASE, wait_until='networkidle')
        self.assertEqual(response.status, 200)
        expect(self.page.get_by_role('link', name='Naren Srini', exact=True).first).to_be_visible()
        expect(self.page.get_by_role('heading', name='From exploratory AI to dependable systems.')).to_be_visible()
        self.page.get_by_role('link', name='Explore selected work', exact=True).click()
        expect(self.page.get_by_role('heading', name='Selected work', exact=True)).to_be_visible()
        self.assertEqual(self.errors, [])

if __name__ == '__main__':
    unittest.main(verbosity=2)
