import os
import re
import unittest
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect

BASE=os.environ.get('PORTFOLIO_URL','http://127.0.0.1:4324')
PAGES=['/','/about/','/research/safety-signals/']

class ConnectedPagesTests(unittest.TestCase):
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
        self.page.set_default_timeout(6000)
        self.errors=[]
        self.page.on('pageerror',lambda e:self.errors.append(str(e)))
    def tearDown(self):
        self.context.close()
    def test_home_story_research_and_product_anchors_form_a_real_reading_path(self):
        self.page.goto(BASE,wait_until='networkidle')
        self.page.get_by_role('link',name='About me',exact=True).click()
        expect(self.page.get_by_role('heading',name='About me',exact=True)).to_be_visible()
        self.page.get_by_role('navigation',name='Main navigation').get_by_role('link',name='Research',exact=True).click()
        self.page.get_by_role('link',name='Explore the research case',exact=True).first.click()
        expect(self.page.get_by_role('heading',name='From safety signals to product decisions.',exact=True)).to_be_visible()
        self.page.get_by_role('link',name='Naren Srini',exact=True).click()
        self.page.locator('[data-product-preview]').first.locator('[data-product-open]').click()
        self.assertEqual(urlparse(self.page.url).path,'/')
        expect(self.page.get_by_role('dialog')).to_be_visible()
        self.page.keyboard.press('Escape')
        expect(self.page.get_by_role('dialog')).not_to_be_visible()
        self.assertEqual(self.errors,[])
    def test_three_pages_reflow_at_phone_tablet_and_desktop_widths_in_both_themes(self):
        for theme in ['light','dark']:
            context=self.browser.new_context(color_scheme=theme,reduced_motion='reduce')
            page=context.new_page()
            try:
                for width in [320,390,768,1024,1440]:
                    page.set_viewport_size({'width':width,'height':1000})
                    for path in PAGES:
                        with self.subTest(theme=theme,width=width,path=path):
                            response=page.goto(BASE+path,wait_until='networkidle')
                            self.assertEqual(response.status,200)
                            expect(page.locator('html')).to_have_attribute('data-theme',theme)
                            self.assertEqual(page.locator('main h1').count(),1)
                            self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth-innerWidth'),1)
                            self.assertEqual(page.evaluate('getComputedStyle(document.documentElement).scrollBehavior'),'auto')
                            self.assertGreaterEqual(page.locator('main h1').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)'),34)
            finally:context.close()
    def test_reading_and_native_disclosures_work_without_javascript(self):
        context=self.browser.new_context(java_script_enabled=False,viewport={'width':390,'height':844})
        page=context.new_page()
        try:
            page.goto(BASE,wait_until='networkidle')
            expect(page.locator('[data-delivery-stage]')).to_have_count(0)
            page.get_by_role('link',name='About me',exact=True).click()
            page.locator('details.story-process > summary').click()
            self.assertIn('Leave a product the next team can own.',page.locator('main').inner_text())
            expect(page.locator('[data-delivery-stage]')).to_have_count(7)
            expect(page.get_by_role('navigation',name='Delivery stages')).to_be_visible()
            expect(page.get_by_role('heading',name='About me',exact=True)).to_be_visible()
            page.get_by_role('navigation',name='Main navigation').get_by_role('link',name='Research',exact=True).click()
            page.get_by_role('link',name='Explore the research case',exact=True).first.click()
            expect(page.locator('[data-lab-controls]')).not_to_be_visible()
            expect(page.locator('[data-lab-action]')).to_have_text('Allow')
            page.locator('summary').filter(has_text=re.compile('abstract',re.I)).click()
            expect(page.get_by_text('Abstract: AI service providers supply',exact=False)).to_be_visible()
        finally:context.close()
    def test_exploration_causes_no_network_requests_or_storage_writes(self):
        self.page.add_init_script("""window.__storageWrites=[];const original=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){window.__storageWrites.push(k);return original.call(this,k,v)};""")
        self.page.goto(BASE+'/research/safety-signals/',wait_until='networkidle')
        self.page.evaluate('document.fonts.ready')
        self.page.evaluate('window.__storageWrites=[]')
        requests=[]
        self.page.on('request',lambda r:requests.append(r.url))
        self.page.get_by_role("group", name="Scenario", exact=True).get_by_role("radio", name="Boundary case", exact=True).check()
        self.page.get_by_role("group", name="Policy context", exact=True).get_by_role("radio", name="High-stakes assistant", exact=True).check()
        expect(self.page.locator('[data-lab-action]')).to_have_text('Safety Escalation')
        self.page.get_by_role("group", name="Scenario", exact=True).get_by_role("radio", name="Disallowed request", exact=True).check()
        self.page.get_by_label('Prior session violations',exact=True).fill('3')
        expect(self.page.locator('[data-lab-action]')).to_have_text('Terminate Session')
        self.page.get_by_role('button',name='Reset exploration',exact=True).click()
        expect(self.page.locator('[data-lab-action]')).to_have_text('Allow')
        self.page.wait_for_load_state('networkidle')
        self.assertEqual(requests,[])
        self.assertEqual(self.page.evaluate('window.__storageWrites'),[])
        self.assertEqual(self.errors,[])
    def test_delivery_cobalt_guide_and_open_chapters_preserve_both_themes(self):
        for theme,background in [('light','rgb(23, 87, 220)'),('dark','rgb(18, 61, 148)')]:
            self.page.emulate_media(color_scheme=theme,reduced_motion='reduce')
            self.page.goto(BASE+'/about/',wait_until='networkidle')
            self.page.locator('details.story-process > summary').click()
            guide=self.page.locator('[data-delivery-guide]')
            self.assertEqual(guide.evaluate('e=>getComputedStyle(e).backgroundColor'),background)
            self.assertEqual(guide.evaluate('e=>getComputedStyle(e).color'),'rgb(255, 255, 255)')
            selected=guide.get_by_role('link',name='Discover',exact=True)
            self.assertEqual(selected.evaluate('e=>getComputedStyle(e).backgroundColor'),'rgb(255, 255, 255)')
            self.assertEqual(selected.evaluate('e=>getComputedStyle(e).color'),background)
            self.assertEqual(guide.get_by_role('link',name='Research',exact=True).evaluate('e=>getComputedStyle(e).color'),'rgb(224, 233, 255)')
            expect(self.page.locator('.delivery-chapter__output span')).to_have_count(7)
            self.page.keyboard.press('Tab')
            for label in ['Research','Design','Build','Validate','Ship','Handover','Discover']:
                control=guide.get_by_role('link',name=label,exact=True)
                control.focus()
                self.assertEqual(control.evaluate('e=>getComputedStyle(e).outlineStyle'),'solid')
                self.page.keyboard.press('Enter')
                expect(control).to_have_attribute('aria-current','step')
            bounds=guide.bounding_box()
            self.assertGreater(bounds['width'],200)
            self.assertGreater(bounds['height'],300)

    def test_theme_controls_survive_unavailable_local_storage(self):
        self.page.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new DOMException('Storage blocked','SecurityError')}})")
        self.page.goto(BASE,wait_until='networkidle')
        self.page.get_by_role('switch', name='Dark mode', exact=True).check()
        expect(self.page.locator('html')).to_have_attribute('data-theme','dark')
        self.assertEqual(self.errors,[])
    def test_core_text_palette_has_readable_contrast_in_both_themes(self):
        def luminance(rgb):
            channels=[v/255 for v in rgb]
            linear=[v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4 for v in channels]
            return sum(c*w for c,w in zip(linear,[0.2126,0.7152,0.0722]))
        def ratio(a,b):
            high,low=sorted([luminance(a),luminance(b)],reverse=True)
            return (high+0.05)/(low+0.05)
        for theme in ['light','dark']:
            self.page.emulate_media(color_scheme=theme)
            self.page.goto(BASE,wait_until='networkidle')
            pairs=self.page.evaluate("""() => {let s=getComputedStyle(document.documentElement);return ['--ground','--surface','--soft'].flatMap(bg=>['--ink','--muted','--accent'].map(fg=>({bg,fg,a:s.getPropertyValue(bg).trim(),b:s.getPropertyValue(fg).trim()})))}""")
            for pair in pairs:
                def parse(value):
                    if value.startswith('#'):
                        h=value[1:];h=''.join(c*2 for c in h) if len(h)==3 else h
                        return [int(h[i:i+2],16) for i in [0,2,4]]
                    return [float(v) for v in re.findall(r'[\d.]+',value)[:3]]
                with self.subTest(theme=theme,pair=(pair['fg'],pair['bg'])):
                    self.assertGreaterEqual(ratio(parse(pair['a']),parse(pair['b'])),4.5)

if __name__=='__main__':unittest.main(verbosity=2)
