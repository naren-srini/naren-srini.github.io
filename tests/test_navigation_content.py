import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE=os.environ.get('PORTFOLIO_URL','http://127.0.0.1:4324')

class NavigationContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime=sync_playwright().start()
        cls.browser=cls.runtime.chromium.launch(channel='chrome',headless=True)
    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.runtime.stop()
    def setUp(self):
        self.context=self.browser.new_context(viewport={'width':1440,'height':1000})
        self.page=self.context.new_page()
        self.page.set_default_timeout(5000)
    def tearDown(self): self.context.close()

    def test_home_actions_have_real_page_destinations_and_secondary_role_context(self):
        self.page.goto(BASE,wait_until='networkidle')
        expect(self.page.locator('.intro-actions').get_by_role('link',name='View my work',exact=True)).to_have_attribute('href','/work/')
        expect(self.page.locator('.intro-actions').get_by_role('link',name='About me',exact=True)).to_have_attribute('href','/about/')
        role=self.page.locator('.product-intro .role-line').bounding_box()
        thesis=self.page.locator('.product-thesis').bounding_box()
        heading=self.page.locator('main h1').bounding_box()
        self.assertGreater(role['y'],thesis['y']+thesis['height'])
        self.assertAlmostEqual(role['x'],heading['x'],delta=2)
        self.assertIn('Senior AI Research Engineer',self.page.locator('.role-line').inner_text())

    def test_about_unifies_story_and_original_profile_without_data_loss(self):
        self.page.goto(BASE+'/about/',wait_until='networkidle')
        expect(self.page.locator('main h1')).to_have_text('I think about the whole product.')
        text=self.page.locator('main').text_content()
        for fragment in ['The customer comes before the model.','I didn’t begin my career in Generative AI.','Master of Engineering','Small Language Models','Kannada']:
            self.assertIn(fragment,text)
        expect(self.page.locator('[data-education]')).to_have_count(2)
        expect(self.page.locator('[data-language]')).to_have_count(7)
        expect(self.page.locator('main h1')).to_have_count(1)

if __name__=='__main__': unittest.main(verbosity=2)
