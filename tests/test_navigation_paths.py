import os
import unittest
from playwright.sync_api import sync_playwright

BASE=os.environ.get('PORTFOLIO_URL','http://127.0.0.1:4325')

class NavigationPathTests(unittest.TestCase):
    def test_in_page_indexes_never_send_the_reader_to_another_page(self):
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True)
            context=browser.new_context(reduced_motion='reduce')
            page=context.new_page()
            try:
                for path,selector in [('/work/','nav.section-nav[aria-label="Work sections"]'),('/credentials/','nav.section-nav'),('/story/','nav.story-contents[aria-label="On this page"]')]:
                    with self.subTest(path=path):
                        page.goto(BASE+path,wait_until='networkidle')
                        self.assertEqual(page.locator(selector).count(),1)
                        external_destinations=page.locator(selector).evaluate('''nav => [...nav.querySelectorAll('a[href]')].filter(a=>new URL(a.href).pathname!==location.pathname).map(a=>({label:a.textContent.trim(),href:a.getAttribute('href')}))''')
                        self.assertEqual(external_destinations,[], 'Local indexes must contain only same-page anchors; related pages belong in section navigation.')
            finally:
                context.close();browser.close()

if __name__=='__main__': unittest.main(verbosity=2)
