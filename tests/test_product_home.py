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

    def test_delivery_index_is_native_keyboard_navigation_with_complete_evidence(self):
        self.page.emulate_media(reduced_motion='reduce')
        self.page.goto(BASE+'/about/',wait_until='networkidle')
        self.page.locator('details.story-process > summary').click()
        expect(self.page.locator('[data-delivery-stage]')).to_have_count(7)
        link=self.page.get_by_role('navigation',name='Delivery stages').get_by_role('link',name='Handover',exact=True)
        link.focus()
        self.page.keyboard.press('Enter')
        self.page.wait_for_url('**/#delivery-handover')
        expect(link).to_have_attribute('aria-current','step')
        expect(self.page.locator('#delivery-handover')).to_contain_text('document architecture')
        expect(self.page.locator('#delivery-handover')).to_contain_text('A product package with clear ownership')
        self.page.get_by_role('navigation',name='Delivery stages').get_by_role('link',name='Research',exact=True).click()
        expect(self.page.locator('#delivery-research')).to_contain_text('Explore possibilities, then build evidence.')
        expect(self.page.locator('[data-delivery-link][aria-current="step"]')).to_have_count(1)
        self.assertEqual(self.errors,[])

if __name__=='__main__':unittest.main(verbosity=2)
