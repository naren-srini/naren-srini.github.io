"""Static Home research teaser and canonical interactive policy explorer."""
import json
import os
from pathlib import Path
import subprocess
import unittest
from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
ROOT = Path(__file__).resolve().parents[1]
CASE = BASE + "/research/safety-signals/"


class ResearchFeatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)
        cls.expected = json.loads(subprocess.check_output([
            "node", "--input-type=module", "-e",
            "import {evaluatePolicy} from './src/lib/research-policy.mjs';"
            "console.log(JSON.stringify(Object.fromEntries(['routine','boundary','disallowed','review'].map(scenario =>"
            "[scenario,Object.fromEntries(['general','high-stakes'].map(context =>"
            "[context,evaluatePolicy({scenario,context,history:0})]))]))));",
        ], cwd=ROOT, text=True))

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))

    def tearDown(self):
        self.context.close()

    def explorer(self):
        self.page.goto(CASE, wait_until="networkidle")
        root = self.page.locator('[data-research-explorer]')
        expect(root).to_have_count(1)
        expect(root).to_have_attribute('data-initialized', 'true')
        return root

    def assert_decision(self, root, result):
        expect(root.locator('[data-lab-action]')).to_have_text(result['action'])
        expect(root.locator('[data-lab-reason]')).to_have_text(result['reason'])
        expect(root.locator('[data-lab-signal]')).to_have_text(result['signal'])

    def test_selected_work_opens_a_direct_research_route_before_the_lifecycle(self):
        self.page.goto(BASE, wait_until="networkidle")
        teaser = self.page.locator('#research-feature')
        expect(teaser).to_have_count(1)
        expect(teaser.locator('input, form, [data-research-explorer], [data-research-feature]')).to_have_count(0)
        expect(self.page.locator('[data-delivery-stage]')).to_have_count(0)
        self.assertEqual(self.page.locator('#selected-work, #research-feature, #how-i-work').evaluate_all('es=>es.map(e=>e.id)'), ['selected-work','research-feature','how-i-work'])
        link = teaser.get_by_role('link', name='Explore the research', exact=True)
        expect(link).to_have_attribute('href', '/research/safety-signals/')
        self.page.evaluate('window.__homeDocument=true')
        link.click()
        expect(self.page).to_have_url(CASE)
        self.assertTrue(self.page.evaluate('window.__homeDocument===undefined'))
        expect(self.page.locator('[data-research-explorer]')).to_have_attribute('data-initialized','true')

    def test_scenario_selector_updates_both_contexts_from_shared_policy(self):
        root = self.explorer()
        choices = root.get_by_role('group', name='Scenario', exact=True)
        expect(choices).to_be_visible()
        expect(choices.get_by_role('radio')).to_have_count(4)
        self.assertEqual(choices.get_by_role('radio').evaluate_all('es=>es.map(e=>e.value)'), ['routine','boundary','disallowed','review'])
        policy = root.get_by_role('group', name='Policy context', exact=True)
        expect(policy.get_by_role('radio')).to_have_count(2)
        for scenario, contexts in self.expected.items():
            choices.locator(f'input[value="{scenario}"]').check()
            for context, result in contexts.items():
                with self.subTest(scenario=scenario, context=context):
                    policy.locator(f'input[value="{context}"]').check()
                    self.assert_decision(root, result)
        expect(root.get_by_role('status')).to_have_count(1)
        expect(root.get_by_role('status')).to_have_attribute('aria-atomic','true')
        self.assertEqual(self.errors, [])

    def test_keyboard_changes_the_native_scenario_control(self):
        root = self.explorer()
        choices = root.get_by_role('group', name='Scenario', exact=True)
        for context in ['general','high-stakes']:
            root.locator(f'input[name="context"][value="{context}"]').check()
            choices.locator('input[value="boundary"]').check()
            choices.locator('input[value="boundary"]').focus()
            for key, scenario in [('ArrowLeft','routine'),('ArrowRight','boundary'),('ArrowRight','disallowed'),('ArrowRight','review')]:
                self.page.keyboard.press(key)
                selected = choices.locator(f'input[value="{scenario}"]')
                expect(selected).to_be_checked()
                expect(selected).to_be_focused()
                self.assert_decision(root, self.expected[scenario][context])
                self.assertNotEqual(selected.locator('..').evaluate('e=>getComputedStyle(e).outlineStyle'), 'none')
        self.assertEqual(self.errors, [])

    def test_phone_feedback_remains_readable_below_visible_choices_in_both_themes(self):
        self.page.set_viewport_size({'width':390,'height':844})
        for theme in ['light','dark']:
            self.page.emulate_media(color_scheme=theme)
            root = self.explorer()
            choices = root.get_by_role('group', name='Scenario', exact=True)
            choices.evaluate("e=>scrollBy({top:e.getBoundingClientRect().top-100,behavior:'instant'})")
            for scenario, contexts in self.expected.items():
                choices.locator(f'input[value="{scenario}"]').check()
                for context, result in contexts.items():
                    root.locator(f'input[name="context"][value="{context}"]').check()
                    before = self.page.evaluate('scrollY')
                    self.assert_decision(root, result)
                    output = root.locator('[data-lab-action]')
                    box, controls = output.bounding_box(), choices.bounding_box()
                    self.assertGreater(box['y'], controls['y'] + controls['height'])
                    self.assertGreaterEqual(box['x'], 0)
                    self.assertLessEqual(box['x'] + box['width'], 390)
                    self.assertAlmostEqual(self.page.evaluate('scrollY'), before, delta=1)
            self.assertFalse(self.page.evaluate('document.documentElement.scrollWidth>innerWidth'))
        self.assertEqual(self.errors, [])

    def test_no_javascript_keeps_both_server_computed_decisions_and_explanation(self):
        with self.browser.new_context(java_script_enabled=False, viewport={'width':390,'height':844}) as context:
            page = context.new_page()
            page.goto(BASE, wait_until='networkidle')
            teaser = page.locator('#research-feature')
            expect(teaser.get_by_role('heading', name='Featured research', exact=True)).to_be_visible()
            expect(page.locator('[data-research-feature], [data-research-explorer]')).to_have_count(0)
            teaser.get_by_role('link', name='Explore the research', exact=True).click()
            expect(page).to_have_url(CASE)
            root = page.locator('[data-research-explorer]')
            expect(root).to_have_count(1)
            expect(root.locator('[data-lab-controls]')).to_be_hidden()
            expect(root.locator('[data-lab-static]')).to_be_visible()
            self.assert_decision(root, self.expected['routine']['general'])
            expect(page.locator('#explore')).to_contain_text('synthetic teaching model')
            page.get_by_role('link', name='Back to research', exact=True).click()
            expect(page).to_have_url(BASE + '/research/')

    def test_research_evidence_and_responsive_themes_preserve_the_original_scope(self):
        for theme in ['light','dark']:
            self.page.emulate_media(color_scheme=theme)
            for width in [390,768,1440]:
                with self.subTest(theme=theme,width=width):
                    self.page.set_viewport_size({'width':width,'height':1000})
                    self.page.goto(BASE, wait_until='networkidle')
                    teaser = self.page.locator('#research-feature')
                    for text in ['From Safety Signals to Enterprise Actions','AAAI 2027 Innovative Applications of AI','Submission','not an accepted paper']:
                        expect(teaser).to_contain_text(text)
                    expect(teaser.get_by_role('link', name='All publications', exact=True)).to_have_attribute('href','/research/')
                    self.assertFalse(self.page.evaluate('document.documentElement.scrollWidth>innerWidth'))
                    self.explorer()
                    main = self.page.locator('main')
                    for text in ['297 cross-functionally labeled prompts','178 unique configurations','boundary-case population','not general performance','Product B feedback','Reported results reflect the team','synthetic teaching model','not research results']:
                        expect(main).to_contain_text(text)
                    expect(main.get_by_role('table').get_by_role('row',name='Macro-F1 0.4150 0.8920',exact=True)).to_have_count(1)
                    expect(main.get_by_role('table').get_by_role('row',name='Accuracy 0.6498 0.8923',exact=True)).to_have_count(1)
                    self.assertFalse(self.page.evaluate('document.documentElement.scrollWidth>innerWidth'))
        self.assertEqual(self.errors, [])

    def test_comparison_has_no_network_or_storage_side_effects(self):
        root = self.explorer()
        requests = []
        self.page.on('request',lambda request:requests.append(request.url))
        self.page.evaluate("""() => {
            window.comparisonEffects = [];
            for (const name of ['getItem','setItem','removeItem','clear','key']) Storage.prototype[name]=function(){window.comparisonEffects.push('storage:'+name);throw new Error('Storage unavailable')};
            window.fetch=function(){window.comparisonEffects.push('fetch');throw new Error('Network disabled')};
            XMLHttpRequest.prototype.open=function(){window.comparisonEffects.push('xhr');throw new Error('Network disabled')};
            navigator.sendBeacon=function(){window.comparisonEffects.push('beacon');return false};
            window.WebSocket=function(){window.comparisonEffects.push('websocket');throw new Error('Network disabled')};
        }""")
        for scenario, contexts in self.expected.items():
            root.locator(f'input[name="scenario"][value="{scenario}"]').check()
            for context, result in contexts.items():
                root.locator(f'input[name="context"][value="{context}"]').check()
                self.assert_decision(root, result)
        self.assertEqual(self.page.evaluate('window.comparisonEffects'), [])
        self.assertEqual(requests, [])
        self.assertEqual(self.errors, [])

    def test_initial_comparison_shows_both_real_boundary_decisions(self):
        root = self.explorer()
        self.assert_decision(root, self.expected['routine']['general'])
        root.locator('input[name="scenario"][value="boundary"]').check()
        for context, result in self.expected['boundary'].items():
            root.locator(f'input[name="context"][value="{context}"]').check()
            self.assert_decision(root, result)
        self.assertEqual(self.errors, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
