import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4324')

class RefreshTests(unittest.TestCase):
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
        self.page.set_default_timeout(5000)
        self.errors = []
        self.page.on('pageerror', lambda e: self.errors.append(str(e)))

    def tearDown(self):
        self.context.close()

    def test_home_personal_identity_links_to_real_product_contributions(self):
        response = self.page.goto(BASE, wait_until='networkidle')
        self.assertEqual(response.status, 200)
        expect(self.page.get_by_role('heading', name='Naren Srini.', exact=True)).to_be_visible()
        expect(self.page.get_by_role('link', name='About me', exact=True)).to_have_attribute('href', '/about/')
        expect(self.page.locator('[data-product-preview]')).to_have_count(3)
        expect(self.page.locator('[data-product-preview]').first.locator('[data-product-open]')).to_have_attribute('href', '/work/products/advisor-underwriting/')
        self.assertEqual(self.errors, [])

    def test_research_explorer_is_explicitly_illustrative_and_changes_policy_decisions(self):
        response = self.page.goto(BASE + '/research/safety-signals/', wait_until='networkidle')
        self.assertEqual(response.status, 200)
        expect(self.page.get_by_role('heading', name='From signal to decision.', exact=True)).to_be_visible()
        expect(self.page.locator('[data-lab-action]')).to_have_text('Allow')
        expect(self.page.get_by_text('Illustrative policy model', exact=True)).to_be_visible()
        self.page.get_by_role("group", name="Scenario", exact=True).get_by_role("radio", name="Boundary case", exact=True).check()
        self.page.get_by_role("group", name="Policy context", exact=True).get_by_role("radio", name="High-stakes assistant", exact=True).check()
        expect(self.page.locator('[data-lab-action]')).to_have_text('Safety Escalation')
        self.page.get_by_role("group", name="Scenario", exact=True).get_by_role("radio", name="Disallowed request", exact=True).check()
        expect(self.page.locator('[data-lab-action]')).to_have_text('Block')
        self.page.get_by_label('Prior session violations', exact=True).fill('3')
        expect(self.page.locator('[data-lab-action]')).to_have_text('Terminate Session')
        self.page.get_by_role('button', name='Reset exploration', exact=True).click()
        expect(self.page.locator('[data-lab-action]')).to_have_text('Allow')
        self.assertEqual(self.errors, [])

if __name__ == '__main__':
    unittest.main(verbosity=2)
