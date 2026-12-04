import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE=os.environ.get('PORTFOLIO_URL','http://127.0.0.1:4324')

class ProductHomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime=sync_playwright().start()
        cls.browser=cls.runtime.chromium.launch(channel='chrome',headless=True)
    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()
    def setUp(self):
        self.context=self.browser.new_context(viewport={'width':1440,'height':1000})
        self.page=self.context.new_page()
        self.page.set_default_timeout(5000)
        self.errors=[]
        self.page.on('pageerror',lambda e:self.errors.append(str(e)))
    def tearDown(self):
        self.context.close()
    def test_home_names_real_products_and_preserves_formal_role(self):
        response=self.page.goto(BASE,wait_until='networkidle')
        self.assertEqual(response.status,200)
        expect(self.page.get_by_role('heading',name='Naren Srini.',exact=True)).to_be_visible()
        expect(self.page.locator('[data-product-preview]')).to_have_count(3)
        for name in ['Manulife Advisor AI Underwriting Assistant','Group Benefits Knowedgebot','VOICE Bot']:
            expect(self.page.locator('[data-product-preview]').get_by_role('heading',name=name,exact=True)).to_be_visible()
        expect(self.page.locator('.role-line')).to_contain_text('Senior AI Research Engineer')
        expect(self.page.get_by_role('link',name='About me',exact=True)).to_have_attribute('href','/about/')
        expect(self.page.get_by_role('link',name='Explore the research',exact=True)).to_have_attribute('href','/research/safety-signals/')
        self.assertEqual(self.errors,[])
    def test_named_products_are_searchable_when_full_text_index_is_unavailable(self):
        self.page.route('**/pagefind/**',lambda route:route.abort())
        self.page.goto(BASE+'/search/',wait_until='networkidle')
        self.page.get_by_label('Search public work',exact=True).fill('VOICE Bot')
        self.page.get_by_role('button',name='Search',exact=True).click()
        expect(self.page.locator('#search-results').get_by_role('link',name='VOICE Bot',exact=True)).to_have_attribute('href','/work/products/voice-bot/')
        self.assertEqual(self.errors,[])

    def test_lifecycle_exploration_is_keyboard_operable_and_updates_evidence(self):
        self.page.goto(BASE,wait_until='networkidle')
        expect(self.page.locator('#lifecycle-heading')).to_have_text('Understand the problem before proposing a model.')
        self.page.get_by_role('button',name='Handover',exact=True).focus()
        self.page.keyboard.press('Enter')
        expect(self.page.get_by_role('button',name='Handover',exact=True)).to_have_attribute('aria-pressed','true')
        expect(self.page.locator('#lifecycle-heading')).to_have_text('Leave a product the next team can own.')
        expect(self.page.locator('#lifecycle-description')).to_contain_text('document architecture')
        self.page.get_by_role('button',name='Research',exact=True).click()
        expect(self.page.locator('#lifecycle-heading')).to_have_text('Explore possibilities, then build evidence.')
        expect(self.page.locator('[data-lifecycle][aria-pressed="true"]')).to_have_count(1)
        self.assertEqual(self.errors,[])

if __name__=='__main__':unittest.main(verbosity=2)
