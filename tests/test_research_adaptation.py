"""Research-driven, production-browser portfolio regressions."""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4325').rstrip('/')


class ResearchAdaptationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel='chrome', headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_mobile_navigation_initialization_keeps_the_reading_position_stable(self):
        for path in ['/', '/research/safety-signals/']:
            with self.subTest(path=path):
                context = self.browser.new_context(viewport={'width':390,'height':1000})
                try:
                    page = context.new_page()
                    page.add_init_script('''window.__shifts=[];
                    new PerformanceObserver(list=>{for(const e of list.getEntries())
                      if(!e.hadRecentInput)window.__shifts.push({value:e.value,sources:e.sources.map(s=>({node:s.node?.className,previous:s.previousRect.y,current:s.currentRect.y}))})
                    }).observe({type:'layout-shift',buffered:true});''')
                    cdp = context.new_cdp_session(page)
                    cdp.send('Network.enable')
                    cdp.send('Network.setCacheDisabled', {'cacheDisabled':True})
                    cdp.send('Emulation.setCPUThrottlingRate', {'rate':4})
                    cdp.send('Network.emulateNetworkConditions', {'offline':False,'latency':100,'downloadThroughput':1.6*1024*1024/8,'uploadThroughput':0.75*1024*1024/8})
                    page.goto(BASE+path, wait_until='networkidle')
                    page.evaluate('document.fonts.ready')
                    expect(page.locator('.site-header')).to_have_attribute('data-navigation-ready','true')
                    shifts = page.evaluate('window.__shifts')
                    self.assertLessEqual(sum(s['value'] for s in shifts), 0.1, shifts)
                finally:
                    context.close()
    def test_mobile_navigation_survives_disabled_or_failed_javascript(self):
        for javascript in [False, True]:
            with self.subTest(javascript=javascript):
                context = self.browser.new_context(java_script_enabled=javascript, viewport={'width':390,'height':844})
                try:
                    page = context.new_page()
                    if javascript:
                        # Astro inlines small modules, so aborting .js requests
                        # does not simulate failure. Allow only the classic
                        # bootstrap script under a restrictive test CSP.
                        import base64
                        import hashlib
                        import re
                        def block_modules(route):
                            if route.request.resource_type != 'document':
                                route.continue_()
                                return
                            response = route.fetch()
                            body = response.text()
                            classics = re.findall(r'<script>(.*?)</script>', body, re.S)
                            self.assertTrue(classics)
                            hashes = ["'sha256-" + base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() + "'" for s in classics]
                            headers = dict(response.headers)
                            headers['content-security-policy'] = 'script-src ' + ' '.join(hashes) + "; object-src 'none'"
                            route.fulfill(response=response, headers=headers)
                        page.route('**/*', block_modules)
                    page.goto(BASE+'/', wait_until='networkidle')
                    self.assertIsNone(page.locator('.site-header').get_attribute('data-navigation-ready'))
                    self.assertIsNone(page.locator('html').get_attribute('data-navigation-pending'))
                    nav = page.get_by_role('navigation', name='Main navigation', exact=True)
                    for label in ['Home','Work','Research','Experience','About','Connect']:
                        expect(nav.get_by_role('link', name=label, exact=True)).to_be_visible()
                    self.assertEqual(page.locator('.site-header').evaluate('el=>getComputedStyle(el).position'), 'static')
                    self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth-innerWidth'),1)
                    nav.get_by_role('link', name='Connect', exact=True).click()
                    expect(page.get_by_role('heading', name='Connect', exact=True)).to_be_visible()
                finally:
                    context.close()

    def test_math_styles_only_load_on_pages_that_render_math(self):
        context = self.browser.new_context()
        try:
            page = context.new_page()
            for path in ['/', '/work/', '/connect/']:
                with self.subTest(path=path):
                    page.goto(BASE+path, wait_until='networkidle')
                    has_math_fonts = page.evaluate("() => Array.from(document.styleSheets).some(s=>Array.from(s.cssRules).some(r=>r.cssText.includes('font-family: KaTeX_Main'))) ")
                    self.assertFalse(has_math_fonts, 'Non-math pages load the KaTeX font stylesheet')
            for path in ['/research/', '/research/safety-signals/']:
                with self.subTest(path=path):
                    page.goto(BASE+path, wait_until='networkidle')
                    math = page.locator('.katex').first
                    self.assertGreater(page.locator('.katex').count(),0)
                    self.assertIn('KaTeX', math.evaluate('el=>getComputedStyle(el).fontFamily'))
        finally:
            context.close()

    def test_hiring_leaders_get_an_explicit_role_conversation_path(self):
        context = self.browser.new_context(viewport={'width':390,'height':844})
        try:
            page = context.new_page()
            for path, selector in [('/', '#connect'), ('/connect/', '.contact-page')]:
                with self.subTest(path=path):
                    page.goto(BASE+path, wait_until='networkidle')
                    section = page.locator(selector)
                    self.assertRegex(section.inner_text(), r'(?i)\brole\b')
                    action = section.get_by_role('link', name='Discuss a role' if path=='/' else 'LinkedIn profile of Naren Srini', exact=True)
                    expect(action).to_have_attribute('href','/connect/' if path=='/' else 'https://www.linkedin.com/in/snarayanan-dev/')
                    self.assertNotIn('Available now', section.inner_text())
                    self.assertEqual(section.locator('form').count(),0)
                    if path=='/':
                        action.click()
                        expect(page).to_have_url(BASE + '/connect/')
                        expect(page.locator('.contact-page').get_by_role('link',name='LinkedIn profile of Naren Srini',exact=True)).to_have_attribute('href','https://www.linkedin.com/in/snarayanan-dev/')
        finally:
            context.close()


if __name__ == '__main__':
    unittest.main(verbosity=2)
