"""Responsive composition: related project baselines and undistorted icons."""
import json
import os
from pathlib import Path
import unittest
from playwright.sync_api import sync_playwright, expect
from test_navigation import EXISTING_ROUTES

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")


class ResponsiveCompositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(
            viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"
        )
        self.page = self.context.new_page()

    def tearDown(self):
        self.context.close()

    def test_related_project_figures_and_titles_have_shared_baselines(self):
        failures = []
        for route in ["/", "/work/"]:
            self.page.goto(BASE + route, wait_until="load")
            self.page.evaluate("document.fonts.ready")
            for width in [701, 768, 850, 1024, 1280, 1440, 1920]:
                self.page.set_viewport_size({"width": width, "height": 1000})
                metrics = self.page.locator("[data-product-preview]").evaluate_all("""nodes =>
                    nodes.filter(e => ['group-benefits','voice-bot'].includes(e.dataset.project)).map(e => {
                        const f=e.querySelector('figure').getBoundingClientRect();
                        const h=e.querySelector('h3').getBoundingClientRect();
                        return {project:e.dataset.project,figureX:f.x,figureY:f.y,figureWidth:f.width,headingY:h.y};
                    })""")
                self.assertEqual(len(metrics), 2)
                first, second = metrics
                if abs(first["figureX"] - second["figureX"]) > 1:
                    for key in ["figureY", "figureWidth", "headingY"]:
                        if abs(first[key] - second[key]) > 1:
                            failures.append({"route": route, "width": width, "metric": key, "projects": metrics})
        self.assertEqual(failures, [], json.dumps(failures, indent=2))

    def test_project_svg_viewports_keep_their_intrinsic_aspect_ratio(self):
        failures = []
        self.page.goto(BASE + "/work/", wait_until="load")
        for width in [320, 390, 600, 768, 850, 1024, 1280, 1440, 1920]:
            self.page.set_viewport_size({"width": width, "height": 1000})
            metrics = self.page.locator(".project-art > svg").evaluate_all("""nodes => nodes.map(e => {
                const r=e.getBoundingClientRect(), v=e.viewBox.baseVal;
                return {project:e.closest('[data-project]').dataset.project,width:r.width,height:r.height,expectedHeight:r.width*v.height/v.width};
            })""")
            self.assertEqual(len(metrics), 3)
            failures.extend({"viewport": width, **m} for m in metrics if abs(m["height"] - m["expectedHeight"]) > 1)
        self.assertEqual(failures, [], json.dumps(failures, indent=2))

    def test_action_and_navigation_icons_stay_square_at_responsive_widths(self):
        failures = []
        for route in ["/", "/work/", "/about/", "/research/safety-signals/", "/experience/", "/connect/"]:
            self.page.goto(BASE + route, wait_until="load")
            icons = self.page.locator('a svg[viewBox="0 0 24 24"], button svg[viewBox="0 0 24 24"]')
            expect(icons).not_to_have_count(0)
            for width in [320, 600, 768, 1024, 1440]:
                self.page.set_viewport_size({"width": width, "height": 1000})
                metrics = icons.evaluate_all("""nodes => nodes.map(e => {
                    const r=e.getBoundingClientRect();
                    return {width:r.width,height:r.height,action:e.closest('a,button').textContent.trim().slice(0,100)};
                }).filter(r => r.width > 0 && r.height > 0 && Math.abs(r.width-r.height) > .25)""")
                failures.extend({"route": route, "viewport": width, **m} for m in metrics)
        self.assertEqual(failures, [], json.dumps(failures, indent=2))

    def test_narrow_research_comparison_stacks_without_splitting_action_words(self):
        session = self.context.new_cdp_session(self.page)
        session.send("Page.enable")
        for font in [16, 24, 32]:
            session.send("Page.setFontSizes", {"fontSizes": {"standard": font, "fixed": font}})
            for width in [320, 390, 768, 1440]:
                with self.subTest(font=font, width=width):
                    self.page.set_viewport_size({"width": width, "height": 1000})
                    self.page.goto(BASE + "/", wait_until="load")
                    self.page.evaluate("document.fonts.ready")
                    self.assertEqual(self.page.locator("html").evaluate("e=>parseFloat(getComputedStyle(e).fontSize)"), font)
                    expect(self.page.locator('[data-research-feature], [data-comparison-action]')).to_have_count(0)
                    expect(self.page.locator('#research-feature a[href="/research/safety-signals/"]')).to_have_count(1)
                    self.assertFalse(self.page.evaluate('document.documentElement.scrollWidth>innerWidth'))
                    self.page.goto(BASE + '/research/safety-signals/',wait_until='networkidle')
                    expect(self.page.locator('[data-research-explorer]')).to_have_attribute('data-initialized','true')
                    self.page.locator('input[name="scenario"][value="boundary"]').check()
                    self.page.locator('input[name="context"][value="high-stakes"]').check()
                    actions = self.page.locator('[data-lab-action]')
                    expect(actions).to_have_count(1)
                    expect(actions).to_have_text('Safety Escalation')
                    metrics = actions.evaluate_all("""nodes=>nodes.map(e=>{
                        const r=e.getBoundingClientRect(), broken=[];
                        const walker=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);
                        for(let node;node=walker.nextNode();){
                            for(const match of node.textContent.matchAll(/\\S+/g)){
                                const range=document.createRange();range.setStart(node,match.index);range.setEnd(node,match.index+match[0].length);
                                if(range.getClientRects().length>1)broken.push(match[0]);
                            }
                        }
                        const textRange=document.createRange();textRange.selectNodeContents(e);
                        return {text:e.textContent,left:r.left,right:r.right,textRight:textRange.getBoundingClientRect().right,broken};
                    })""")
                    self.assertFalse(any(m["broken"] for m in metrics), str(metrics))
                    self.assertFalse(any(m['textRight'] > m['right'] + 1 for m in metrics), str(metrics))
                    if width <= 390:
                        self.assertAlmostEqual(metrics[0]['left'],self.page.locator('[data-lab-reason]').bounding_box()['x'],delta=1)
                    self.assertGreaterEqual(metrics[0]['left'],0)
                    self.assertLessEqual(metrics[0]['right'],width)
                    self.assertFalse(self.page.evaluate('document.documentElement.scrollWidth>innerWidth'))

    def test_research_teaser_arrow_keeps_size_and_label_alignment(self):
        session = self.context.new_cdp_session(self.page)
        session.send("Page.enable")
        for font in [16, 24, 32]:
            session.send("Page.setFontSizes", {"fontSizes": {"standard": font, "fixed": font}})
            for width in [320, 390]:
                with self.subTest(font=font, width=width):
                    self.page.set_viewport_size({"width": width, "height": 1000})
                    self.page.goto(BASE + "/", wait_until="load")
                    self.page.evaluate("document.fonts.ready")
                    metrics = self.page.locator('#research-feature a[href="/research/"]').evaluate("""e=>{
                        const icon=e.querySelector('svg').getBoundingClientRect();
                        const node=Array.from(e.childNodes).find(n=>n.nodeType===Node.TEXT_NODE&&n.textContent.trim());
                        const range=document.createRange();range.selectNodeContents(node);
                        const label=range.getBoundingClientRect();
                        return {width:icon.width,height:icon.height,iconCenter:icon.y+icon.height/2,textCenter:label.y+label.height/2};
                    }""")
                    self.assertAlmostEqual(metrics["width"], 20, delta=.25, msg=str(metrics))
                    self.assertAlmostEqual(metrics["height"], 20, delta=.25, msg=str(metrics))
                    self.assertLessEqual(abs(metrics["iconCenter"]-metrics["textCenter"]), 4, str(metrics))

    def test_all_nineteen_routes_keep_content_inside_the_responsive_reading_area(self):
        routes = [*EXISTING_ROUTES, "/404.html"]
        self.assertEqual(len(routes), 19)
        self.assertEqual(len(set(routes)), 19)
        widths = [320, 360, 390, 480, 600, 700, 701, 768, 850, 1024, 1280, 1440, 1920]
        evidence = os.environ.get("RESPONSIVE_EVIDENCE_DIR")
        output = Path(evidence) / "route-layouts.jsonl" if evidence else None
        if output:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text("")
        failures = []
        checked = 0
        for theme in ["light", "dark"]:
            self.page.emulate_media(color_scheme=theme)
            for route in routes:
                response = self.page.goto(BASE + route, wait_until="load")
                self.assertIn(response.status, [200, 404] if route == "/404.html" else [200])
                self.assertEqual(self.page.locator("main h1").count(), 1)
                self.page.evaluate("document.fonts.ready")
                for width in widths:
                    self.page.set_viewport_size({"width": width, "height": 1000})
                    result = self.page.evaluate("""() => {
                        const limit=document.documentElement.clientWidth;
                        const selectors='main h1, main h2, main h3, main img, main svg[role="img"], .project-visual, .project-copy';
                        const outside=Array.from(document.querySelectorAll(selectors)).flatMap(e => {
                            const r=e.getBoundingClientRect();
                            return r.width>0 && r.height>0 && (r.left < -1 || r.right > limit+1)
                                ? [{tag:e.tagName,text:(e.getAttribute('aria-label')||e.textContent).trim().slice(0,100),left:r.left,right:r.right}]:[];
                        });
                        return {overflow:document.documentElement.scrollWidth>innerWidth,outside};
                    }""")
                    row = {"route": route, "theme": theme, "width": width, **result}
                    checked += 1
                    if output:
                        with output.open("a") as stream:
                            stream.write(json.dumps(row) + "\n")
                    if result["overflow"] or result["outside"]:
                        failures.append(row)
        self.assertEqual(checked, len(routes) * len(widths) * 2)
        self.assertEqual(failures, [], json.dumps(failures, indent=2))
        print(f"Responsive route matrix: {checked} layouts across {len(routes)} routes and both themes")


if __name__ == "__main__":
    unittest.main(verbosity=2)
