"""Fresh acceptance tests for the approved Research Gallery, not legacy migrations."""
import json,os,re,sys,unittest
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_source import BIO,EDUCATION,FACTS
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_site import inventory
URL=os.environ.get('PORTFOLIO_URL','http://127.0.0.1:4329').rstrip('/')
ARTIFACTS=Path(os.environ.get('PORTFOLIO_EVIDENCE',str(ROOT/'artifacts/browser')))
CORE=['/','/work/','/research/','/experience/','/about/','/connect/','/research/safety-signals/']
WIDTHS=[320,390,768,1440,1920]
PRODUCTS=[('Manulife Advisor AI Underwriting Assistant','advisor-underwriting'),('Group Benefits Knowedgebot','group-benefits'),('VOICE Bot','voice-bot')]
CONTRAST=(ROOT/'tests/contrast.js').read_text()
class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw=sync_playwright().start();cls.browser=cls.pw.chromium.launch(channel='chrome',headless=True)
        ARTIFACTS.mkdir(parents=True,exist_ok=True)
    @classmethod
    def tearDownClass(cls):cls.browser.close();cls.pw.stop()
    def setUp(self):self.errors=[];self.failed_resources=[];self.contexts=[];self.page=self.new_page()
    def tearDown(self):
        try:self.assertEqual(self.errors,[]);self.assertEqual(self.failed_resources,[])
        finally:
            result=getattr(self,'_outcome').result
            failed=bool(self.errors or self.failed_resources) or any(test.id().startswith(self.id()) for test,_ in result.failures+result.errors)
            retained=['quick_views','search_real','automatically_animates','native_scroll','theme_switch_is']
            for index,context in enumerate(self.contexts):
                path=ARTIFACTS/(self.id().rsplit('.',1)[-1]+f'-{index}.zip')
                try:
                    if failed or any(name in self.id() for name in retained):context.tracing.stop(path=str(path))
                    else:context.tracing.stop()
                finally:context.close()
    def new_page(self,width=1440,theme='light',js=True,motion='reduce',init=None):
        context=self.browser.new_context(viewport={'width':width,'height':1000},color_scheme=theme,java_script_enabled=js,reduced_motion=motion)
        self.contexts.append(context)
        if init:context.add_init_script(init)
        context.tracing.start(screenshots=True,snapshots=True,sources=False)
        page=context.new_page();page.set_default_timeout(7000)
        page.on('pageerror',lambda error:self.errors.append(str(error)))
        page.on('requestfailed',lambda request:self.failed_resources.append(request.url+' '+str(request.failure)) if request.url.startswith(URL) and request.failure!='net::ERR_ABORTED' else None)
        page.on('response',lambda response:self.failed_resources.append(str(response.status)+' '+response.url) if response.url.startswith(URL) and response.status>=400 and response.request.resource_type!='document' else None)
        return page
    def go(self,route,page=None):
        page=page or self.page;response=page.goto(URL+route,wait_until='load');self.assertIsNotNone(response);self.assertEqual(response.status,200)
        doc=inventory(ROOT/'dist').get(route)
        if doc and doc.refresh:expect(page).to_have_url(URL+doc.refresh)
        page.evaluate('document.fonts.ready');return page
    def contrast(self,page):
        result=page.evaluate(CONTRAST);self.assertGreater(result['checked'],10);self.assertEqual(result['issues'],[],json.dumps(result['issues'][:12],indent=2))
        return result['checked']
    def overflow(self,page):
        value=page.evaluate('Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth');self.assertLessEqual(value,1)
    def base(self,page):
        expect(page.locator('main')).to_have_count(1);expect(page.locator('main h1')).to_have_count(1);expect(page.locator('main h1')).to_be_visible()
        self.assertGreater(len(page.locator('main').inner_text()),80);self.overflow(page)
        self.assertEqual(page.locator('a[href="/"]').count(),1);self.assertEqual(page.locator('a[href="/"]').get_attribute('class'),'wordmark')
        self.assertEqual(page.locator('.primary-navigation a .navigation-label').all_text_contents(),['Work','Research','Experience','About','Connect'])
        self.assertNotRegex(page.locator('main').inner_text(),r'(?i)conceptual illustration|play the illustration|original profile from linkedin')
    def record(self,name,page,data):
        (ARTIFACTS/(name+'.json')).write_text(json.dumps({'test':self.id(),'url':page.url,'browser':self.browser.version,**data},indent=2)+'\n')
    def test_every_built_route_loads_in_both_themes(self):
        docs=inventory(ROOT/'dist');self.assertEqual(len(docs),20)
        count=0
        for theme in ['light','dark']:
            for route in docs:
                with self.subTest(theme=theme,route=route):
                    page=self.new_page(theme=theme);self.go(route,page);expect(page.locator('main h1')).to_have_count(1);expect(page.locator('main h1')).to_be_visible();self.overflow(page);count+=1
        self.record('all-routes',self.page,{'route_theme_cases':count,'routes':list(docs)})
    def test_home_thesis_bio_anchor_and_no_product_previews(self):
        page=self.go('/');expect(page.locator('.gallery-thesis')).to_have_text('I research, design and build AI products from zero to one')
        expect(page.locator('[data-approved-bio] p')).to_have_text(BIO)
        self.assertEqual(page.locator('.gallery-exhibit,[data-product-open]').count(),0)
        self.assertEqual(page.locator('main a[href^="/work/products/"]').count(),0)
        link=page.get_by_role('link',name='Get to know me',exact=True);link.click();expect(page).to_have_url(URL+'/#about-me')
        top=page.locator('#about-me').evaluate('e=>e.getBoundingClientRect().top')
        self.assertGreaterEqual(top,page.locator('.site-header').evaluate('e=>e.getBoundingClientRect().bottom')-1);self.assertLess(top,1000)
        expect(page.locator('#research-feature .research-status')).to_contain_text(re.compile('submission|submitted',re.I))
    def test_work_has_three_equal_exhibits_and_single_product_routes(self):
        page=self.go('/work/');cards=page.locator('.gallery-exhibit');expect(cards).to_have_count(3)
        widths=[]
        for index,(name,slug) in enumerate(PRODUCTS):
            card=cards.nth(index);expect(card.locator('h3 a')).to_have_text(name);expect(card.locator(f'a[href="/work/products/{slug}/"]')).to_have_count(1)
            expect(card.locator('[data-product-open]')).to_be_visible();expect(card.locator('[data-product-open]')).to_have_attribute('type','button')
            expect(card.locator('svg')).not_to_have_count(0);widths.append(card.bounding_box()['width'])
        self.assertLessEqual(max(widths)-min(widths),1)
        self.assertRegex(cards.nth(0).inner_text(),r'(?i)team');self.assertNotRegex(cards.inner_text() if cards.count()==1 else ' '.join(cards.all_inner_texts()),r'MLflow|OpenTelemetry|DeepEval|LangGraph|\d+%')
    def test_product_pages_lead_with_contributions(self):
        for name,slug in PRODUCTS:
            with self.subTest(product=slug):
                page=self.go('/work/products/'+slug+'/');expect(page.locator('main h1')).to_have_text(name)
                expect(page.locator('.product-detail-sections > section h2').first).to_have_text('What I contributed')
                expect(page.locator('main [data-gallery-art] svg')).not_to_have_count(0)
    def test_all_quick_views_are_modal_keyboard_contained_and_restore_focus(self):
        for width in [390,1440]:
            for name,slug in PRODUCTS:
                with self.subTest(width=width,product=slug):
                    page=self.new_page(width=width);self.go('/work/',page)
                    trigger=page.get_by_role('button',name='Quick view: '+name,exact=True);trigger.scroll_into_view_if_needed();trigger.focus()
                    before=page.evaluate('scrollY');trigger.press('Enter');dialog=page.get_by_role('dialog',name=name,exact=True);expect(dialog).to_be_visible()
                    self.assertTrue(dialog.evaluate("e=>e.matches(':modal')"));expect(dialog).to_have_css('opacity','1')
                    expect(dialog.get_by_role('link',name='Open full page',exact=True)).to_have_attribute('href','/work/products/'+slug+'/')
                    for _ in range(9):
                        page.keyboard.press('Tab');self.assertTrue(dialog.evaluate('e=>e.contains(document.activeElement)'))
                    page.keyboard.press('Escape');expect(page.locator('dialog[open]')).to_have_count(0);expect(trigger).to_be_focused()
                    expect(page.locator('body')).not_to_have_css('position','fixed');self.assertLessEqual(abs(page.evaluate('scrollY')-before),2)
                    trigger.click();page.get_by_role('dialog',name=name,exact=True).get_by_role('button',name='Close product details',exact=True).click();expect(trigger).to_be_focused()
    def test_progressive_enhancement_without_scripts_or_dialog_support(self):
        for init,js in [(None,False),('HTMLDialogElement.prototype.showModal=undefined',True)]:
            page=self.new_page(width=390,js=js,init=init);self.go('/work/',page)
            expect(page.locator('.gallery-exhibit')).to_have_count(3);expect(page.locator('[data-product-open]')).to_have_count(3)
            for button in page.locator('[data-product-open]').all():expect(button).to_be_hidden()
            link=page.get_by_role('link',name=PRODUCTS[0][0],exact=True);link.click();expect(page).to_have_url(URL+'/work/products/advisor-underwriting/');expect(page.locator('main h1')).to_have_text(PRODUCTS[0][0])
    def test_about_native_seven_stage_disclosure_without_javascript(self):
        page=self.new_page(width=390,js=False);self.go('/about/',page);expect(page.locator('[data-approved-bio] p')).to_have_text(BIO)
        expect(page.locator('#education .section-heading p')).to_have_text(EDUCATION)
        expect(page.get_by_text(re.compile('original profile',re.I))).to_have_count(0)
        disclosure=page.locator('#handover');self.assertFalse(disclosure.evaluate('e=>e.open'));disclosure.locator('summary').click();self.assertTrue(disclosure.evaluate('e=>e.open'))
        expect(page.locator('[data-delivery-stage]')).to_have_count(7);expect(page.locator('[data-delivery-link]')).to_have_count(7)
        self.assertEqual(page.locator('[data-delivery-stage]').evaluate_all('es=>es.map(e=>e.dataset.deliveryStage)'),['discover','research','design','build','validate','ship','handover'])
        for link in page.locator('[data-delivery-link]').all():self.assertTrue(link.get_attribute('href').startswith('#delivery-'))
        self.overflow(page)
    def test_research_preserves_publications_sources_and_status(self):
        page=self.go('/research/');publications=FACTS['portfolio-archive']['publications'];expect(page.locator('[data-publication]')).to_have_count(len(publications))
        expect(page.locator('main a[href="/research/safety-signals/"]')).to_have_count(1)
        for item in publications:
            article=page.locator('[data-publication]').filter(has=page.locator('h2',has_text=item['title']))
            expect(article).to_have_count(1);expect(article.locator('.publication-status')).to_have_text(item['status'])
            if item.get('url'):expect(article.locator('a[href="'+item['url']+'"]')).to_have_count(1)
            details=article.locator('details');details.evaluate('e=>e.open=true');expect(details.locator('.detail-body p')).to_have_count(len(item['paragraphs']))
            for paragraph,original in zip(details.locator('.detail-body p').all(),item['paragraphs'],strict=True):
                for chunk in re.split(r'\$[^$\n]+\$',original):
                    if chunk.strip():expect(paragraph).to_contain_text(chunk.strip())
        sources=sorted(set(item['source'] for item in publications));self.assertEqual(sorted(page.locator('.publication-sources a').evaluate_all('es=>es.map(e=>e.getAttribute("href"))')),sources)
    def keyboard_to(self,page,target,limit=20):
        for _ in range(limit):
            page.keyboard.press('Tab')
            if target.evaluate('e=>e===document.activeElement'):return
        self.fail('Keyboard traversal did not reach '+str(target))
    def test_mobile_menu_navigation_and_escape(self):
        for name,path in [('Work','/work/'),('Research','/research/'),('Experience','/experience/'),('About','/about/'),('Connect','/connect/')]:
            page=self.new_page(width=390);self.go('/',page);menu=page.locator('.site-header').get_by_role('button',name='Menu',exact=True)
            self.keyboard_to(page,menu);expect(menu).to_be_focused();page.keyboard.press('Enter');expect(menu).to_have_attribute('aria-expanded','true')
            page.keyboard.press('Escape');expect(menu).to_have_attribute('aria-expanded','false');expect(menu).to_be_focused()
            page.keyboard.press('Space');expect(menu).to_have_attribute('aria-expanded','true')
            link=page.locator('.primary-navigation').get_by_role('link',name=name,exact=True);self.keyboard_to(page,link);expect(link).to_be_focused()
            page.keyboard.press('Enter');expect(page).to_have_url(URL+path);expect(page.locator('main h1')).to_be_visible()
    def atomic_theme(self,page):
        states=page.evaluate('''async probe=>{const contrast=(0,eval)('('+probe+')');const input=document.querySelector('#theme-toggle');input.checked=!input.checked;input.dispatchEvent(new Event('change',{bubbles:true}));const states=[contrast()];await new Promise(r=>requestAnimationFrame(r));states.push(contrast());await new Promise(r=>requestAnimationFrame(r));states.push(contrast());return states;}''',CONTRAST)
        for state in states:self.assertGreater(state['checked'],10);self.assertEqual(state['issues'],[],json.dumps(state['issues'][:5]))
        return states
    def test_theme_switch_is_contrast_safe_in_the_same_rendering_turn(self):
        page=self.go('/work/');self.atomic_theme(page);self.atomic_theme(page)
        # Disable only the controller's finishing seam, not browser CSS transitions.
        page.evaluate('window.__qa_getAnimations=document.getAnimations.bind(document);document.getAnimations=()=>[]')
        with self.assertRaises(AssertionError):self.atomic_theme(page)
        page.evaluate('document.getAnimations=window.__qa_getAnimations')
    def test_theme_switch_persists_across_navigation(self):
        page=self.go('/');switch=page.get_by_role('switch',name='Dark mode',exact=True);expect(switch).not_to_be_checked();switch.check()
        expect(page.locator('html')).to_have_attribute('data-theme','dark');expect(page.locator('body')).to_have_css('background-color','rgb(21, 36, 30)')
        page.locator('.primary-navigation').get_by_role('link',name='Work',exact=True).click();expect(page).to_have_url(URL+'/work/');expect(page.get_by_role('switch',name='Dark mode',exact=True)).to_be_checked()
        page.get_by_role('switch',name='Dark mode',exact=True).uncheck();expect(page.locator('body')).to_have_css('background-color','rgb(249, 248, 242)');self.contrast(page)
    def test_keyboard_skip_and_focus_indicator(self):
        page=self.go('/');page.keyboard.press('Tab');skip=page.get_by_role('link',name='Skip to content',exact=True);expect(skip).to_be_focused();expect(skip).to_be_visible()
        skip.press('Enter');expect(page).to_have_url(URL+'/#main')
        link=page.locator('.wordmark');link.focus();style=link.evaluate('e=>({outline:getComputedStyle(e).outlineStyle,width:parseFloat(getComputedStyle(e).outlineWidth)})')
        self.assertNotEqual(style['outline'],'none');self.assertGreaterEqual(style['width'],2)
    def search_microgrid(self,page):
        self.go('/search/',page);query=page.get_by_role('searchbox',name='Search the portfolio',exact=True);query.fill('microgrid');query.press('Enter')
        expect(page.locator('#search-results a').first).to_be_visible()
        expect(page.locator('#search-status')).not_to_have_text('Searching…')
        return query
    def full_text_search(self,page):
        self.search_microgrid(page)
        # The real controller marks degraded results; a resource request alone proves nothing.
        self.assertRegex(page.locator('#search-status').inner_text(),r'^\d+ results?\.$')
        expect(page.locator('#search-results a[href="/projects/"]')).to_be_visible()
        loaded=page.evaluate('''async()=>{const index=await import('/pagefind/pagefind.js');const response=await index.search('microgrid');return await Promise.all(response.results.map(async hit=>{const data=await hit.data();return {url:data.url,title:data.meta.title};}));}''')
        self.assertGreater(len(loaded),0);self.assertIn('/projects/',[item['url'] for item in loaded])
        self.record('search-loaded-index',page,{'query':'microgrid','loaded_index_results':loaded,'status':page.locator('#search-status').inner_text()})
    def test_search_real_index_empty_and_hostile_queries(self):
        page=self.page;self.full_text_search(page);query=page.get_by_role('searchbox',name='Search the portfolio',exact=True)
        query.fill('zzzzunfindableportfoliozzzz');query.press('Enter');expect(page.locator('#search-results a')).to_have_count(0);expect(page.locator('#search-status')).to_contain_text('No matches.')
        hostile='<img src=x onerror="window.__unsafe=true">';query.fill(hostile);query.press('Enter')
        # Pagefind may legitimately match punctuation-heavy input; await its real
        # terminal full-text status before checking rendering/execution safety.
        expect(page.locator('#search-status')).to_have_text(re.compile(r'^(?:\d+ results?\.|No matches\. Try another term or browse selected work\.)$'))
        self.assertIsNone(page.evaluate('window.__unsafe'));expect(page.locator('#search-results img')).to_have_count(0)
        links=page.locator('#search-results a').evaluate_all('es=>es.map(e=>({text:e.textContent,href:e.getAttribute("href"),origin:e.origin,path:e.pathname+e.search+e.hash,children:e.children.length}))')
        for link in links:
            self.assertEqual(link['origin'],URL);self.assertEqual(link['href'],link['path']);self.assertTrue(link['href'].startswith('/'));self.assertEqual(link['children'],0);self.assertTrue(link['text'])
        self.record('search-hostile-real-index',page,{'query':hostile,'status':page.locator('#search-status').inner_text(),'links':links,'unsafe':page.evaluate('window.__unsafe'),'injected_images':page.locator('#search-results img').count()})
    def broken_search_module(self,page):
        page.route('**/pagefind/pagefind.js',lambda route:route.fulfill(status=200,content_type='application/javascript',body="export async function search(query){window.__qa_failed_search_calls=(window.__qa_failed_search_calls||0)+1;throw new Error('QA index.search failure');}"))
    def test_full_text_guard_rejects_loaded_module_with_throwing_search(self):
        page=self.page;self.broken_search_module(page)
        with self.assertRaisesRegex(AssertionError,'Full-text search is unavailable'):self.full_text_search(page)
        self.assertEqual(page.evaluate('window.__qa_failed_search_calls'),1)
    def test_search_summary_fallback_after_index_search_failure(self):
        page=self.page;self.broken_search_module(page);query=self.search_microgrid(page)
        self.assertEqual(page.evaluate('window.__qa_failed_search_calls'),1)
        expect(page.locator('#search-status')).to_contain_text('Full-text search is unavailable; showing summary matches.')
        expect(page.locator('#search-results a[href="/projects/"]')).to_be_visible()
        query.fill('zzzzunfindableportfoliozzzz');query.press('Enter');expect(page.locator('#search-results a')).to_have_count(0)
        expect(page.locator('#search-status')).to_contain_text('No summary matches. Full-text search is unavailable;')
    def test_connect_only_real_contact_channels(self):
        page=self.go('/connect/');self.assertEqual(page.locator('main a').evaluate_all('es=>es.map(e=>e.getAttribute("href"))'),['https://www.linkedin.com/in/snarayanan-dev/','https://github.com/naren-srini'])
        expect(page.locator('main form, main textarea')).to_have_count(0);self.assertNotRegex(page.locator('main').inner_text(),r'(?i)available immediately|download.*resume|[\w.+-]+@[\w.-]+\.[a-z]{2,}')
    def test_policy_explorer_controls_and_reset(self):
        page=self.go('/research/safety-signals/');root=page.locator('[data-research-explorer]');expect(root).to_contain_text("not the paper's model or Manulife policy")
        action=root.locator('[data-lab-action]');expect(action).to_have_text('Allow')
        page.get_by_role('radio',name='Boundary case',exact=True).check();expect(action).to_have_text('Allow')
        page.get_by_role('radio',name='High-stakes assistant',exact=True).check();expect(action).to_have_text('Safety Escalation')
        page.get_by_role('radio',name='Disallowed request',exact=True).check();expect(action).to_have_text('Block')
        slider=page.get_by_role('slider',name='Prior session violations',exact=True);slider.focus();slider.press('End');expect(slider).to_have_value('3');expect(action).to_have_text('Terminate Session')
        page.get_by_role('button',name='Reset exploration',exact=True).click();expect(action).to_have_text('Allow');expect(slider).to_have_value('0')
    def motion(self,page):
        names=page.locator('.hero-art [data-gallery-art]').evaluate("e=>e.getAnimations({subtree:true}).filter(a=>a.playState==='running'&&a.animationName?.startsWith('gallery-')).map(a=>a.animationName)")
        self.assertGreaterEqual(len(names),3);return names
    def test_home_static_art_and_reading_without_javascript(self):
        page=self.new_page(width=320,js=False);self.go('/',page);self.base(page)
        expect(page.locator('.hero-art svg')).to_be_visible();expect(page.locator('[data-approved-bio] p')).to_have_text(BIO)
        self.assertEqual(page.locator('.hero-art [data-gallery-art]').evaluate('e=>e.getAnimations({subtree:true}).length'),0)
        expect(page.locator('button')).to_have_count(1) # Only the structurally present, hidden Menu button.
        expect(page.get_by_role('button',name='Menu',exact=True)).to_have_count(0)
        self.contrast(page)
    def test_unavailable_storage_keeps_theme_and_policy_controls_working(self):
        page=self.new_page(init="Storage.prototype.getItem=()=>{throw Error('Storage blocked')};Storage.prototype.setItem=()=>{throw Error('Storage blocked')}")
        self.go('/research/safety-signals/',page);page.get_by_role('switch',name='Dark mode',exact=True).check();expect(page.locator('html')).to_have_attribute('data-theme','dark')
        page.get_by_role('radio',name='Disallowed request',exact=True).check();expect(page.locator('[data-lab-action]')).to_have_text('Block')
        page.get_by_role('button',name='Reset exploration',exact=True).click();expect(page.locator('[data-lab-action]')).to_have_text('Allow');self.contrast(page)
    def art_progress(self,page):
        page.bring_to_front();self.assertEqual(page.evaluate('document.visibilityState'),'visible')
        progress=page.locator('.hero-art [data-gallery-art]').evaluate("""async e=>{
          const a=e.getAnimations({subtree:true}).find(a=>a.animationName==='gallery-orbit');
          if(!a)throw Error('No actual gallery-orbit animation');
          await Promise.race([a.ready,new Promise((_,reject)=>setTimeout(()=>reject(Error('Animation clock not ready')),500))]);
          const before=a.currentTime,start=performance.now();let frames=0;
          do{await new Promise(requestAnimationFrame);frames++}while(a.currentTime<=before&&performance.now()-start<250);
          return {before,after:a.currentTime,frames,elapsed:performance.now()-start,pending:a.pending}
        }""")
        self.assertIsNotNone(progress['before']);self.assertIsNotNone(progress['after']);self.assertFalse(progress['pending']);self.assertLessEqual(progress['elapsed'],250);self.assertGreater(progress['after'],progress['before']);return progress
    def test_art_automatically_animates_and_reduced_motion_cancels(self):
        page=self.new_page(motion='no-preference');self.go('/',page)
        art=page.locator('.hero-art [data-gallery-art]');expect(art).to_have_attribute('data-motion-state','playing');self.motion(page)
        progress=self.art_progress(page)
        page.emulate_media(reduced_motion='reduce');expect(art).to_have_attribute('data-motion-state','reduced');self.assertEqual(art.evaluate('e=>e.getAnimations({subtree:true}).length'),0)
        expect(art.locator('svg')).to_be_visible();expect(page.get_by_role('button',name=re.compile('play.*illustration',re.I))).to_have_count(0)
        self.record('automatic-art',page,{'observed_progress':progress})
    def test_native_scroll_and_history_restore(self):
        page=self.go('/');page.get_by_role('link',name='Get to know me',exact=True).click();expect(page).to_have_url(URL+'/#about-me');before=page.evaluate('scrollY');self.assertGreater(before,100)
        # A trusted header click can auto-scroll its hit target before departure.
        # The browser restores the actual pagehide snapshot, not an earlier frame.
        page.evaluate("addEventListener('pagehide',()=>sessionStorage.setItem('__qa_departure',String(scrollY)),{once:true})")
        page.locator('.primary-navigation').get_by_role('link',name='Research',exact=True).click();expect(page).to_have_url(URL+'/research/')
        stored=page.evaluate("sessionStorage.getItem('__qa_departure')");self.assertIsNotNone(stored);departure=float(stored);self.assertGreaterEqual(departure,0)
        page.go_back(wait_until='load');expect(page).to_have_url(URL+'/#about-me')
        expect(page.locator('#about-me')).to_be_in_viewport();restored=page.evaluate('scrollY');self.assertLessEqual(abs(restored-departure),2)
        self.record('native-history',page,{'before_header_click':before,'departure_pagehide':departure,'restored':restored})
        page.go_forward(wait_until='load');expect(page).to_have_url(URL+'/research/');expect(page.locator('main h1')).to_have_text('Research & publications')
    def test_404_has_working_recovery_routes(self):
        response=self.page.goto(URL+'/not-a-real-portfolio-page/',wait_until='load');self.assertEqual(response.status,404);expect(self.page.locator('main h1')).to_have_text('Page not found')
        self.page.get_by_role('link',name='Return to selected work',exact=True).click();expect(self.page).to_have_url(URL+'/work/');expect(self.page.locator('.gallery-exhibit')).to_have_count(3)
    def test_contrast_and_overflow_guards_reject_real_mutations(self):
        page=self.go('/');self.contrast(page);self.overflow(page)
        style=page.add_style_tag(content='main .gallery-thesis{color:rgb(150,150,150)!important;background:rgb(150,150,150)!important}')
        with self.assertRaises(AssertionError):self.contrast(page)
        style.evaluate('e=>e.remove()');self.contrast(page)
        style=page.add_style_tag(content='body{min-width:4000px!important}')
        with self.assertRaises(AssertionError):self.overflow(page)
        style.evaluate('e=>e.remove()');self.overflow(page)
    def test_motion_guard_rejects_disabled_art_animation(self):
        page=self.new_page(motion='no-preference');self.go('/',page);self.motion(page);page.add_style_tag(content='.gallery-art *{animation:none!important}')
        with self.assertRaises(AssertionError):self.motion(page)
    def test_motion_progress_guard_rejects_a_frozen_real_animation_clock(self):
        page=self.new_page(motion='no-preference');self.go('/',page);self.motion(page);self.art_progress(page)
        page.locator('.hero-art [data-gallery-art]').evaluate("e=>e.getAnimations({subtree:true}).find(a=>a.animationName==='gallery-orbit').playbackRate=0")
        with self.assertRaises(AssertionError):self.art_progress(page)
    def test_modality_guard_rejects_nonmodal_open_attribute(self):
        page=self.go('/work/');page.get_by_role('button',name='Quick view: '+PRODUCTS[0][0],exact=True).click();dialog=page.locator('dialog[open]');self.assertTrue(dialog.evaluate("e=>e.matches(':modal')"))
        dialog.evaluate("e=>{e.close();e.setAttribute('open','')}")
        with self.assertRaises(AssertionError):self.assertTrue(dialog.evaluate("e=>e.matches(':modal')"))
    def test_hover_focus_and_disclosure_text_contrast(self):
        for theme in ['light','dark']:
            page=self.new_page(theme=theme);self.go('/about/',page);summary=page.locator('#handover > summary');summary.click();self.contrast(page)
            summary.hover();self.contrast(page);summary.focus();self.contrast(page)
            self.go('/research/safety-signals/',page);page.get_by_role('radio',name='Boundary case',exact=True).check();self.contrast(page)
            page.get_by_role('radio',name='High-stakes assistant',exact=True).check();self.contrast(page)
    def test_capture_desktop_and_phone_evidence(self):
        for route in ['/','/work/','/about/','/research/','/connect/']:
            page=self.go(route);page.screenshot(path=str(ARTIFACTS/((route.strip('/').replace('/','-') or 'home')+'.png')),full_page=True)
        page=self.new_page(width=390,theme='dark');self.go('/',page);page.screenshot(path=str(ARTIFACTS/'home-phone-dark.png'),full_page=True)

def matrix(route,width,theme):
    def check(self):
        page=self.new_page(width=width,theme=theme);self.go(route,page);self.base(page)
        expected='rgb(21, 36, 30)' if theme=='dark' else 'rgb(249, 248, 242)';expect(page.locator('body')).to_have_css('background-color',expected)
        count=self.contrast(page);self.record(f'matrix-{route.strip("/").replace("/","-") or "home"}-{width}-{theme}',page,{'width':width,'theme':theme,'contrast_text_nodes':count})
    return check
for route in CORE:
    for width in WIDTHS:
        for theme in ['light','dark']:
            setattr(Browser,f'test_render_{route.strip("/").replace("/","_") or "home"}_{width}_{theme}',matrix(route,width,theme))
