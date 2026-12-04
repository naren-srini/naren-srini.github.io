"""Regression checks for real short-viewport and reading-control edges."""
import os
import unittest
from playwright.sync_api import sync_playwright

BASE=os.environ.get('PORTFOLIO_URL','http://127.0.0.1:4326').rstrip('/')

class ReadingEdgeCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime=sync_playwright().start()
        cls.browser=cls.runtime.chromium.launch(channel='chrome',headless=True)
    @classmethod
    def tearDownClass(cls):
        cls.browser.close();cls.runtime.stop()

    def interrupt_live_follow(self, kind, interaction):
        """Interrupt in the same browser task that observes real native motion.

        Dispatched pointer/wheel events stress the cancellation path, not physical
        input. Real keyboard, pointer hover and wheel checks remain separate.
        """
        delivery = kind == 'delivery'
        with self.browser.new_context(viewport={'width':390 if delivery else 1440,'height':1000},reduced_motion='no-preference') as context:
            page=context.new_page();page.set_default_timeout(5000)
            page.goto(BASE+('/' if delivery else '/experience/'),wait_until='networkidle')
            result=page.evaluate('''({delivery,interaction})=>new Promise((resolve,reject)=>{
                const nav=document.querySelector(delivery?'[data-delivery-guide]':'.experience-index');
                const scroller=document.querySelector(delivery?'[data-delivery-scroller]':'[data-experience-scroller]');
                const links=nav.querySelectorAll('a');
                const target=document.querySelectorAll(delivery?'[data-delivery-stage]':'[data-role-id]')[delivery?6:10];
                const offset=document.querySelector('.site-header').offsetHeight+(delivery?nav.offsetHeight:0)+40;
                const axis=delivery?'scrollLeft':'scrollTop';
                const max=delivery?scroller.scrollWidth-scroller.clientWidth:scroller.scrollHeight-scroller.clientHeight;
                const timer=setTimeout(()=>reject(Error('No live native follow observed')),4000);
                scroller.addEventListener('scroll',function observe(){
                    const value=scroller[axis];
                    if(value<=2||value>=max-2)return;
                    scroller.removeEventListener('scroll',observe);
                    if(interaction==='focus')links[0].focus({preventScroll:true});
                    else if(interaction==='wheel')nav.dispatchEvent(new WheelEvent('wheel',{deltaX:30,deltaY:30,bubbles:true,cancelable:true}));
                    else if(interaction==='keydown')nav.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true,cancelable:true}));
                    else nav.dispatchEvent(new PointerEvent(interaction,{pointerType:interaction==='pointerdown'?'touch':'mouse',bubbles:interaction!=='pointerenter'}));
                    const start=scroller[axis],y=scrollY,hash=location.hash,historyLength=history.length,focus=document.activeElement;
                    let drift=0;const t=performance.now();
                    function sample(){
                        drift=Math.max(drift,Math.abs(scroller[axis]-start));
                        if(performance.now()-t<450)return requestAnimationFrame(sample);
                        clearTimeout(timer);resolve({value,max,drift,documentDrift:Math.abs(scrollY-y),unchanged:hash===location.hash&&historyLength===history.length&&focus===document.activeElement});
                    }requestAnimationFrame(sample);
                });
                scrollTo({top:target.getBoundingClientRect().top+scrollY-offset,behavior:'instant'});
            })''',{'delivery':delivery,'interaction':interaction})
            self.assertGreater(result['value'],2)
            self.assertLess(result['value'],result['max']-2)
            self.assertLessEqual(result['drift'],1,f'{kind} native inner follow continued after {interaction}: {result}')
            self.assertLessEqual(result['documentDrift'],1)
            self.assertTrue(result['unchanged'])

    def test_delivery_live_follow_is_cancelled_on_deliberate_interaction(self):
        for interaction in ['focus','pointerenter','pointerdown','wheel','keydown']:
            with self.subTest(interaction=interaction):
                self.interrupt_live_follow('delivery',interaction)

    def check_recent_manipulation(self, kind, interaction):
        delivery=kind=='delivery'
        with self.browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce') as context:
            page=context.new_page();page.set_default_timeout(5000)
            page.goto(BASE+('/' if delivery else '/experience/'),wait_until='networkidle')
            initial=page.evaluate('''({delivery,interaction})=>{
                const nav=document.querySelector(delivery?'[data-delivery-guide]':'.experience-index');
                const n=document.querySelector(delivery?'[data-delivery-scroller]':'[data-experience-scroller]');
                if(interaction==='touch'){
                    nav.dispatchEvent(new PointerEvent('pointerenter',{pointerType:'touch'}));
                    nav.dispatchEvent(new PointerEvent('pointerdown',{pointerType:'touch',bubbles:true}));
                }else if(interaction==='wheel')nav.dispatchEvent(new WheelEvent('wheel',{deltaX:40,bubbles:true}));
                else nav.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
                n.scrollTo({left:40,behavior:'instant'});
                const target=document.querySelectorAll(delivery?'[data-delivery-stage]':'[data-role-id]')[delivery?6:10];
                const offset=document.querySelector('.site-header').offsetHeight+(delivery?nav.offsetHeight:0)+40;
                scrollTo({top:target.getBoundingClientRect().top+scrollY-offset,behavior:'instant'});
                return n.scrollLeft;
            }''',{'delivery':delivery,'interaction':interaction})
            page.wait_for_function('''delivery=>delivery?document.querySelector('[data-delivery-journey]').dataset.currentStage==='handover':document.querySelectorAll('[data-experience-link]')[10].hasAttribute('aria-current')''',arg=delivery)
            scroller=page.locator('[data-delivery-scroller]' if delivery else '[data-experience-scroller]')
            self.assertAlmostEqual(scroller.evaluate('n=>n.scrollLeft'),initial,delta=1,msg=f'{kind} overrode a recent {interaction} pan')
            # This is the documented deliberate-interaction cooldown, not a
            # sampling delay. Touch emits no pointerleave; it must still expire.
            page.wait_for_timeout(1600)
            for position in [0,6 if delivery else 10]:
                page.evaluate('''({delivery,position})=>{
                    const nav=document.querySelector(delivery?'[data-delivery-guide]':'.experience-index');
                    const t=document.querySelectorAll(delivery?'[data-delivery-stage]':'[data-role-id]')[position];
                    const offset=document.querySelector('.site-header').offsetHeight+(delivery?nav.offsetHeight:0)+40;
                    scrollTo({top:t.getBoundingClientRect().top+scrollY-offset,behavior:'instant'});
                }''',{'delivery':delivery,'position':position})
                page.wait_for_function('''({delivery,position})=>document.querySelectorAll(delivery?'[data-delivery-link]':'[data-experience-link]')[position].hasAttribute('aria-current')''',arg={'delivery':delivery,'position':position})
            self.assertGreater(scroller.evaluate('n=>n.scrollLeft'),initial+100,'Auto-follow must resume after temporary manual protection, including touch without pointerleave')

    def test_delivery_recent_manual_pan_is_protected_but_not_permanent(self):
        for interaction in ['wheel','touch','keyboard']:
            with self.subTest(interaction=interaction):self.check_recent_manipulation('delivery',interaction)

    def test_experience_live_follow_is_cancelled_on_deliberate_interaction(self):
        for interaction in ['focus','pointerenter','pointerdown','wheel','keydown']:
            with self.subTest(interaction=interaction):
                self.interrupt_live_follow('experience',interaction)

    def test_experience_recent_manual_pan_is_protected_but_not_permanent(self):
        for interaction in ['wheel','touch','keyboard']:
            with self.subTest(interaction=interaction):self.check_recent_manipulation('experience',interaction)

    def check_live_reduced_motion(self, kind):
        delivery=kind=='delivery'
        with self.browser.new_context(viewport={'width':390 if delivery else 1440,'height':1000},reduced_motion='no-preference') as context:
            page=context.new_page();page.set_default_timeout(5000)
            cdp=context.new_cdp_session(page)
            # Hand off on the first actual native-scroll event rather than
            # polling for a midpoint through multiple client round trips.
            page.expose_function('__reduceNow',lambda:cdp.send('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]}))
            page.add_init_script('''(()=>{
                const native=window.matchMedia.bind(window);
                window.matchMedia=query=>{
                    const media=native(query);
                    if(query==='(prefers-reduced-motion: reduce)')media.addEventListener('change',()=>{
                        if(!media.matches)return;
                        const n=document.querySelector('[data-delivery-scroller], [data-experience-scroller]');
                        window.__preferenceStop={x:n.scrollLeft,y:n.scrollTop,goal:window.__followGoal};
                    });
                    return media;
                };
                const scroll=Element.prototype.scrollTo;
                Element.prototype.scrollTo=function(options,...rest){
                    if(this.matches('[data-delivery-scroller], [data-experience-scroller]')&&options?.behavior==='smooth')window.__followGoal={x:Math.min(this.scrollWidth-this.clientWidth,Math.max(0,options.left??this.scrollLeft)),y:Math.min(this.scrollHeight-this.clientHeight,Math.max(0,options.top??this.scrollTop))};
                    return scroll.call(this,options,...rest);
                };
            })()''')
            page.goto(BASE+('/' if delivery else '/experience/'),wait_until='networkidle')
            result=page.evaluate('''delivery=>new Promise((resolve,reject)=>{
                const n=document.querySelector(delivery?'[data-delivery-scroller]':'[data-experience-scroller]');
                let requested=false;
                const timer=setTimeout(()=>reject(Error('No real preference interruption observed')),4000);
                n.addEventListener('scroll',()=>{
                    if(!requested&&(delivery?n.scrollLeft:n.scrollTop)>2){requested=true;window.__reduceNow();}
                });
                const target=document.querySelectorAll(delivery?'[data-delivery-stage]':'[data-role-id]')[delivery?6:10];
                const offset=document.querySelector('.site-header').offsetHeight+(delivery?document.querySelector('[data-delivery-guide]').offsetHeight:0)+40;
                scrollTo({top:target.getBoundingClientRect().top+scrollY-offset,behavior:'instant'});
                function waitForChange(){
                    const start=window.__preferenceStop;
                    if(!start)return requestAnimationFrame(waitForChange);
                    const t=performance.now();let drift=0;
                    function sample(){
                        drift=Math.max(drift,Math.abs(n.scrollLeft-start.x),Math.abs(n.scrollTop-start.y));
                        if(performance.now()-t<450)return requestAnimationFrame(sample);
                        clearTimeout(timer);resolve({start,drift,reduced:matchMedia('(prefers-reduced-motion: reduce)').matches});
                    }sample();
                }waitForChange();
            })''',delivery)
            start=result['start'];axis='x' if delivery else 'y'
            self.assertGreater(start[axis],2)
            self.assertGreater(abs(start['goal'][axis]-start[axis]),2,'The real preference event must interrupt a still-unfinished native follow, not sample its endpoint')
            self.assertTrue(result['reduced'])
            self.assertLessEqual(result['drift'],1,'Enabling reduced motion must stop an in-flight internal follow')

    def test_experience_follow_stops_when_reader_enables_reduced_motion(self):
        self.check_live_reduced_motion('experience')

    def test_delivery_follow_stops_when_reader_enables_reduced_motion(self):
        self.check_live_reduced_motion('delivery')

    def test_delivery_missing_element_scroll_api_keeps_native_interaction_working(self):
        with self.browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce') as context:
            page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
            page.add_init_script('Element.prototype.scrollTo=undefined')
            page.goto(BASE+'/',wait_until='networkidle')
            page.locator('[data-delivery-link="validate"]').focus();page.keyboard.press('Enter')
            page.wait_for_url('**/#delivery-validate')
            page.wait_for_function('document.querySelector("[data-delivery-journey]").dataset.currentStage === "validate"')
            self.assertEqual(errors,[])

    def test_real_pointer_wheel_and_keyboard_keep_deliberate_index_control(self):
        for delivery in [True,False]:
            with self.subTest(delivery=delivery),self.browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce') as context:
                page=context.new_page();page.set_default_timeout(5000)
                page.goto(BASE+('/' if delivery else '/experience/'),wait_until='networkidle')
                nav=page.locator('[data-delivery-guide]' if delivery else '.experience-index')
                scroller=page.locator('[data-delivery-scroller]' if delivery else '[data-experience-scroller]')
                nav.evaluate('''n=>scrollTo({top:n.getBoundingClientRect().top+scrollY-document.querySelector('.site-header').offsetHeight-20,behavior:'instant'})''')
                box=scroller.bounding_box();page.mouse.move(box['x']+box['width']/2,box['y']+20)
                self.assertTrue(nav.evaluate('n=>n.matches(":hover")'))
                page.evaluate("window.__cancelled=[];document.addEventListener('wheel',e=>queueMicrotask(()=>window.__cancelled.push(e.defaultPrevented)),{passive:true})")
                page.mouse.wheel(80,0)
                page.wait_for_function('''delivery=>document.querySelector(delivery?'[data-delivery-scroller]':'[data-experience-scroller]').scrollLeft>20''',arg=delivery)
                # Wait for the real wheel's own scrollend before checking that
                # subsequent passive reading does not overwrite that position.
                page.evaluate('''delivery=>new Promise(resolve=>{
                    const n=document.querySelector(delivery?'[data-delivery-scroller]':'[data-experience-scroller]');
                    let last=n.scrollLeft,stable=0;
                    function sample(){const x=n.scrollLeft;stable=x===last?stable+1:0;last=x;if(stable>=4)resolve();else requestAnimationFrame(sample);}sample();
                })''',delivery)
                manual=scroller.evaluate('n=>n.scrollLeft');page.mouse.move(380,800)
                page.evaluate('''delivery=>{
                    const n=document.querySelector(delivery?'[data-delivery-guide]':'.experience-index');
                    const t=document.querySelectorAll(delivery?'[data-delivery-stage]':'[data-role-id]')[delivery?6:10];
                    scrollTo({top:t.getBoundingClientRect().top+scrollY-document.querySelector('.site-header').offsetHeight-(delivery?n.offsetHeight:0)-40,behavior:'instant'});
                }''',delivery)
                page.wait_for_function('''delivery=>document.querySelectorAll(delivery?'[data-delivery-link]':'[data-experience-link]')[delivery?6:10].hasAttribute('aria-current')''',arg=delivery)
                self.assertAlmostEqual(scroller.evaluate('n=>n.scrollLeft'),manual,delta=1)
                self.assertEqual(page.evaluate('window.__cancelled'),[False])
                links=nav.locator('a');links.first.focus();page.keyboard.press('Tab')
                self.assertTrue(links.nth(1).evaluate('n=>n===document.activeElement'))
                page.keyboard.press('Enter')
                self.assertTrue(page.url.endswith(links.nth(1).get_attribute('href')))

    def test_delivery_follow_yields_to_deliberate_guide_interaction(self):
        for interaction in ['focus','pointer']:
            with self.subTest(interaction=interaction),self.browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce') as context:
                page=context.new_page();page.goto(BASE+'/#delivery-discover',wait_until='networkidle')
                guide=page.locator('[data-delivery-guide]')
                page.wait_for_function('document.querySelector("[data-delivery-journey]").dataset.deliveryReady === "true"')
                if interaction=='focus':page.locator('[data-delivery-link="discover"]').focus()
                else:
                    box=guide.bounding_box();page.mouse.move(box['x']+30,box['y']+30)
                page.locator('[data-delivery-scroller]').evaluate('(e)=>e.scrollLeft=0')
                expected_y=page.evaluate('''()=>{
                    const stage=document.querySelector('#delivery-ship');
                    const offset=document.querySelector('.site-header').getBoundingClientRect().height+document.querySelector('[data-delivery-guide]').getBoundingClientRect().height+40;
                    const y=stage.getBoundingClientRect().top+scrollY-offset;scrollTo({top:y,behavior:'instant'});return Math.round(y);
                }''')
                page.wait_for_function('document.querySelector("[data-delivery-journey]").dataset.currentStage === "ship"')
                self.assertLessEqual(abs(page.locator('[data-delivery-scroller]').evaluate('(e)=>e.scrollLeft')),1,'Automatic following must not move an index being inspected or keyboard-focused')
                self.assertLessEqual(abs(page.evaluate('scrollY')-expected_y),1)
                self.assertTrue(page.url.endswith('#delivery-discover'))
                if interaction=='focus':self.assertEqual(page.evaluate('document.activeElement.dataset.deliveryLink'),'discover')

    def test_delivery_position_has_natural_word_spacing(self):
        with self.browser.new_context() as context:
            page=context.new_page();page.goto(BASE+'/',wait_until='networkidle')
            text=page.locator('.delivery-guide__position').text_content()
            self.assertRegex(text,r'Stage\s+\d{2}\s+of\s+07')

    def test_delivery_reading_line_does_not_extend_below_tiny_viewport(self):
        with self.browser.new_context(viewport={'width':390,'height':200},reduced_motion='reduce') as context:
            page=context.new_page();page.goto(BASE+'/',wait_until='networkidle')
            page.evaluate('''()=>{const t=document.querySelector('#delivery-ship');scrollTo({top:t.getBoundingClientRect().top+scrollY-203,behavior:'instant'});}''')
            page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
            self.assertNotEqual(page.locator('[data-delivery-journey]').get_attribute('data-current-stage'),'ship','A stage below the viewport is not the current reading stage')

    def test_delivery_extreme_heights_keep_native_anchors_and_visible_reading_space(self):
        for font in [16,32]:
            for width in [1440,390]:
                for height in [200,320,500,844,1000]:
                    with self.subTest(font=font,width=width,height=height),self.browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce') as context:
                        page=context.new_page();page.set_default_timeout(5000)
                        cdp=context.new_cdp_session(page);cdp.send('Page.enable')
                        cdp.send('Page.setFontSizes',{'fontSizes':{'standard':font,'fixed':font}})
                        page.goto(BASE+'/',wait_until='networkidle')
                        self.assertEqual(page.locator('html').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)'),font)
                        page.locator('[data-delivery-link="validate"]').focus();page.keyboard.press('Enter')
                        page.wait_for_url('**/#delivery-validate')
                        geometry=page.evaluate('''()=>{
                            const g=document.querySelector('[data-delivery-guide]'),r=g.getBoundingClientRect();
                            const h=document.querySelector('.site-header').getBoundingClientRect();
                            const target=document.querySelector('#delivery-validate').getBoundingClientRect();
                            const title=document.querySelector('#delivery-validate h3').getBoundingClientRect();
                            const compact=matchMedia('(max-width:60rem), (max-height:36rem)').matches;
                            const sticky=getComputedStyle(g).position==='sticky';
                            return {sticky,compact,remaining:innerHeight-h.height-r.height,clearance:sticky&&compact?r.bottom:h.bottom,target:target.top,title:title.top};
                        }''')
                        if geometry['sticky'] and geometry['compact']:
                            self.assertGreaterEqual(geometry['remaining'],6*font-1,'Sticky chrome must leave at least three body-text lines to read')
                        self.assertGreaterEqual(geometry['target'],geometry['clearance']-1)
                        self.assertLess(geometry['title'],height,'Native anchor must place the chapter title inside the viewport, not merely below chrome')
                        self.assertEqual(page.locator('[data-delivery-stage]').count(),7)
                        self.assertTrue(page.locator('#delivery-validate .delivery-chapter__description').evaluate('e=>e.checkVisibility()&&e.scrollHeight<=e.clientHeight+1'))
                        self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth-innerWidth'),1)
                        # A stage just BELOW the viewport cannot already be current.
                        page.evaluate('''()=>{const t=document.querySelector('#delivery-ship');scrollTo({top:t.getBoundingClientRect().top+scrollY-innerHeight-8,behavior:'instant'});}''')
                        page.wait_for_function('''()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))''')
                        current=page.locator('[data-delivery-link][aria-current]').evaluate('e=>[...e.closest("ol").querySelectorAll("a")].indexOf(e)')
                        self.assertLess(current,5,'The read line must not select a stage below the visible viewport')

    def test_experience_extreme_heights_keep_index_and_native_role_reading_usable(self):
        for font in [16,32]:
            for width in [1440,390]:
                for height in [200,320,500,844,1000]:
                    with self.subTest(font=font,width=width,height=height),self.browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce') as context:
                        page=context.new_page();page.set_default_timeout(5000)
                        cdp=context.new_cdp_session(page);cdp.send('Page.enable')
                        cdp.send('Page.setFontSizes',{'fontSizes':{'standard':font,'fixed':font}})
                        page.goto(BASE+'/experience/',wait_until='networkidle')
                        self.assertEqual(page.locator('html').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)'),font)
                        index=page.locator('.experience-index');scroller=page.locator('[data-experience-scroller]')
                        if index.evaluate('n=>getComputedStyle(n).position')=='sticky':
                            first=index.locator('a').first.bounding_box()['height']
                            self.assertGreaterEqual(scroller.evaluate('n=>n.clientHeight'),2*first,'A sticky career index needs space for more than one complete record; otherwise use the horizontal document-flow fallback')
                        else:
                            self.assertGreater(scroller.evaluate('n=>n.scrollWidth-n.clientWidth'),100)
                            self.assertLessEqual(scroller.evaluate('n=>n.scrollHeight-n.clientHeight'),1,'The static fallback must not vertically crop the index text')
                        links=page.locator('[data-experience-link]');self.assertEqual(links.count(),13)
                        link=links.nth(3);target=link.get_attribute('href');link.focus();page.keyboard.press('Enter')
                        page.wait_for_url('**/'+target)
                        geometry=page.locator(target+' h2').evaluate('''e=>({top:e.getBoundingClientRect().top,header:document.querySelector('.site-header').getBoundingClientRect().bottom})''')
                        self.assertGreaterEqual(geometry['top'],geometry['header']-1)
                        self.assertLess(geometry['top'],height,'Native role anchor must put the title inside the viewport')
                        self.assertEqual(page.locator('[data-role-id]').count(),13)
                        self.assertTrue(page.locator(target+' .entry-intro').evaluate('e=>e.checkVisibility()&&e.scrollHeight<=e.clientHeight+1'))
                        summary=page.locator(target+' summary');summary.focus();page.keyboard.press('Enter')
                        self.assertIsNotNone(page.locator(target+' details').get_attribute('open'))
                        self.assertTrue(page.locator(target+' .detail-body').evaluate('e=>e.checkVisibility()'))
                        self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth-innerWidth'),1)

    def test_every_native_anchor_remains_readable_in_tiny_enlarged_windows(self):
        for delivery in [True,False]:
            for width in [1440,390]:
                with self.subTest(delivery=delivery,width=width),self.browser.new_context(viewport={'width':width,'height':200},reduced_motion='reduce') as context:
                    page=context.new_page();page.set_default_timeout(5000)
                    cdp=context.new_cdp_session(page);cdp.send('Page.enable')
                    cdp.send('Page.setFontSizes',{'fontSizes':{'standard':32,'fixed':32}})
                    page.goto(BASE+('/' if delivery else '/experience/'),wait_until='networkidle')
                    links=page.locator('[data-delivery-link]' if delivery else '[data-experience-link]')
                    self.assertEqual(links.count(),7 if delivery else 13)
                    for link in links.all():
                        target=link.get_attribute('href');link.focus();page.keyboard.press('Enter')
                        page.wait_for_url('**/'+target)
                        title=page.locator(target+(' h3' if delivery else ' h2'))
                        geometry=title.evaluate('''e=>{
                            const r=e.getBoundingClientRect(),h=document.querySelector('.site-header').getBoundingClientRect();
                            return {top:r.top,header:h.bottom,visible:e.checkVisibility(),overflow:e.scrollHeight-e.clientHeight};
                        }''')
                        self.assertTrue(geometry['visible'])
                        self.assertGreaterEqual(geometry['top'],geometry['header']-1)
                        self.assertLess(geometry['top'],200,target+' title is outside the visible viewport')
                        self.assertLessEqual(geometry['overflow'],1)
                    self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth-innerWidth'),1)

    def test_resizing_restores_sticky_layout_and_anchor_margin_when_it_fits(self):
        for delivery in [True,False]:
            with self.subTest(delivery=delivery),self.browser.new_context(viewport={'width':1440,'height':200},reduced_motion='reduce') as context:
                page=context.new_page();page.goto(BASE+('/' if delivery else '/experience/'),wait_until='networkidle')
                nav=page.locator('[data-delivery-guide]' if delivery else '.experience-index')
                self.assertEqual(nav.evaluate('n=>getComputedStyle(n).position'),'static')
                for height in [1000,200,500]:
                    page.set_viewport_size({'width':1440,'height':height})
                    expected='static' if height==200 else 'sticky'
                    page.wait_for_function('''({delivery,expected})=>getComputedStyle(document.querySelector(delivery?'[data-delivery-guide]':'.experience-index')).position===expected''',arg={'delivery':delivery,'expected':expected})
                    link=page.locator('[data-delivery-link="validate"]' if delivery else '[data-experience-link]').first
                    target=link.get_attribute('href');link.focus();page.keyboard.press('Enter')
                    page.wait_for_url('**/'+target)
                    geometry=page.locator(target).evaluate('''(e,delivery)=>{
                        const h=document.querySelector('.site-header').getBoundingClientRect();
                        const g=document.querySelector('[data-delivery-guide]');
                        const clearance=delivery&&getComputedStyle(g).position==='sticky'&&matchMedia('(max-width:60rem), (max-height:36rem)').matches?g.getBoundingClientRect().bottom:h.bottom;
                        return {top:e.getBoundingClientRect().top,clearance};
                    }''',delivery)
                    self.assertGreaterEqual(geometry['top'],geometry['clearance']-1)
                    self.assertLess(geometry['top'],height)

    def test_delivery_guide_stays_within_a_short_reading_viewport(self):
        for motion in ['no-preference','reduce']:
            with self.subTest(motion=motion),self.browser.new_context(viewport={'width':1440,'height':500},reduced_motion=motion) as context:
                page=context.new_page();page.goto(BASE+'/',wait_until='networkidle')
                page.locator('[data-delivery-link="validate"]').click()
                page.wait_for_function('document.querySelector("[data-delivery-journey]").dataset.currentStage === "validate"')
                bounds=page.locator('[data-delivery-guide]').bounding_box()
                self.assertLessEqual(bounds['y']+bounds['height'],492,'The sticky guide clips its final navigation item below a short viewport')
                self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth-innerWidth'),1)

if __name__=='__main__':unittest.main()
