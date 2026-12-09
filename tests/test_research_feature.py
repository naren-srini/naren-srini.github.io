"""Homepage policy comparison: run with the isolated Python Playwright runtime."""
import json
import os
from pathlib import Path
import subprocess
import unittest

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
ROOT = Path(__file__).resolve().parents[1]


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

    def test_selected_work_opens_a_direct_research_route_before_the_lifecycle(self):
        self.page.goto(BASE, wait_until="networkidle")
        link = self.page.get_by_role("link", name="One signal. Two product decisions. Try the research comparison", exact=True)
        expect(link).to_have_attribute("href", "#research-feature")
        self.assertTrue(link.evaluate("el => !!(el.compareDocumentPosition(document.querySelector('.delivery-journey')) & Node.DOCUMENT_POSITION_FOLLOWING)"))
        self.assertTrue(link.evaluate("el => !!(el.compareDocumentPosition(document.querySelector('[data-product-preview]')) & Node.DOCUMENT_POSITION_FOLLOWING)"))
        link.click()
        self.page.wait_for_url("**/#research-feature")
        feature = self.page.locator("[data-research-feature]")
        box = feature.bounding_box()
        header = self.page.locator("body > header").bounding_box()
        self.assertGreaterEqual(box["y"], (header["y"] + header["height"] if header else 0))
        self.assertLess(box["y"], 200)
        expect(feature.get_by_role("heading", level=2)).to_be_in_viewport()

    def test_scenario_selector_updates_both_contexts_from_shared_policy(self):
        self.page.goto(BASE, wait_until="networkidle")
        feature = self.page.locator("[data-research-feature]")
        choices = feature.get_by_role("group", name="Scenario", exact=True)
        expect(choices).to_be_visible()
        expect(choices.locator('input[value="boundary"]')).to_be_checked()
        self.assertEqual(choices.get_by_role("radio").evaluate_all("els => els.map(el => el.value)"), ["routine", "boundary", "disallowed", "review"])
        for scenario, contexts in self.expected.items():
            with self.subTest(scenario=scenario):
                choices.locator(f'input[value="{scenario}"]').check()
                for context, result in contexts.items():
                    decision = feature.locator(f'[data-comparison-context="{context}"]')
                    expect(decision.locator("[data-comparison-action]")).to_have_text(result["action"])
                    expect(decision.locator("[data-comparison-reason]")).to_have_text(result["reason"])
                expect(feature.locator("[data-comparison-signal]")).to_have_text(contexts["general"]["signal"])
        expect(feature.get_by_role("status")).to_have_count(1)
        expect(feature.get_by_role("status")).to_have_attribute("aria-atomic", "true")
        expect(feature.locator('[aria-live], output')).to_have_count(0)
        self.assertEqual(self.errors, [])

    def test_keyboard_changes_the_native_scenario_control(self):
        self.page.goto(BASE, wait_until="networkidle")
        choices = self.page.locator("[data-research-feature]").get_by_role("group", name="Scenario", exact=True)
        choices.locator('input[value="boundary"]').focus()
        for key, scenario in [("ArrowLeft", "routine"), ("ArrowRight", "boundary"), ("ArrowRight", "disallowed"), ("ArrowRight", "review")]:
            self.page.keyboard.press(key)
            selected = choices.locator(f'input[value="{scenario}"]')
            expect(selected).to_be_checked()
            expect(selected).to_be_focused()
            for context, result in self.expected[scenario].items():
                expect(self.page.locator(f'[data-comparison-context="{context}"] [data-comparison-action]')).to_have_text(result["action"])
            self.assertNotEqual(selected.locator("..").evaluate("el => getComputedStyle(el).outlineStyle"), "none")
        self.assertEqual(self.errors, [])

    def test_phone_feedback_remains_readable_below_visible_choices_in_both_themes(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        for theme in ["light", "dark"]:
            self.page.emulate_media(color_scheme=theme)
            self.page.goto(BASE, wait_until="networkidle")
            feature = self.page.locator("[data-research-feature]")
            choices = feature.get_by_role("group", name="Scenario", exact=True)
            choices.evaluate("el => window.scrollBy({top:el.getBoundingClientRect().top-100, behavior:'instant'})")
            for scenario, contexts in self.expected.items():
                with self.subTest(theme=theme, scenario=scenario):
                    before = self.page.evaluate("scrollY")
                    choices.locator(f'input[value="{scenario}"]').check()
                    control = choices.bounding_box()
                    boxes = []
                    for index, (context, result) in enumerate(contexts.items()):
                        output = feature.locator(f'[data-comparison-context="{context}"] [data-comparison-action]')
                        expect(output).to_have_text(result["action"])
                        box = output.bounding_box()
                        boxes.append(box)
                        self.assertGreater(box["y"], control["y"] + control["height"])
                        if index == 0:
                            self.assertLess(box["y"] + box["height"] - control["y"] - control["height"], 300)
                        self.assertLessEqual(box["y"] + box["height"], 844)
                        self.assertAlmostEqual(box["x"], control["x"], delta=1)
                        self.assertAlmostEqual(box["width"], control["width"], delta=1)
                    # Preserve immediate first feedback and viewport visibility,
                    # but require the readable stack requested by the user.
                    decisions = feature.locator("[data-comparison-context]")
                    first, second = [node.bounding_box() for node in decisions.all()]
                    self.assertGreaterEqual(second["y"], first["y"] + first["height"])
                    self.assertAlmostEqual(boxes[0]["x"], boxes[1]["x"], delta=1)
                    expect(feature.locator(".research-feature__routes")).to_be_hidden()
                    self.assertAlmostEqual(self.page.evaluate("scrollY"), before, delta=1)
            self.assertFalse(self.page.evaluate("document.documentElement.scrollWidth > innerWidth"))
        self.assertEqual(self.errors, [])

    def test_no_javascript_keeps_both_server_computed_decisions_and_explanation(self):
        context = self.browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
        try:
            page = context.new_page()
            page.goto(BASE, wait_until="networkidle")
            feature = page.locator("[data-research-feature]")
            expect(feature.locator("[data-comparison-controls]")).to_be_hidden()
            expect(feature.locator("[data-comparison-static]")).to_contain_text("Static example: a boundary case")
            expect(feature.locator("[data-comparison-static]")).to_be_visible()
            for key, result in self.expected["boundary"].items():
                decision = feature.locator(f'[data-comparison-context="{key}"]')
                expect(decision.locator("[data-comparison-action]")).to_have_text(result["action"])
                expect(decision.locator("[data-comparison-reason]")).to_have_text(result["reason"])
            expect(feature.get_by_role("link", name="Explore the research", exact=True)).to_have_attribute("href", "/research/safety-signals/")
            page.get_by_role("link", name="One signal. Two product decisions. Try the research comparison", exact=True).click()
            page.wait_for_url("**/#research-feature")
            expect(feature.get_by_role("heading", level=2)).to_be_in_viewport()
        finally:
            context.close()

    def test_research_evidence_and_responsive_themes_preserve_the_original_scope(self):
        for theme in ["light", "dark"]:
            self.page.emulate_media(color_scheme=theme)
            for width in [390, 768, 1440]:
                with self.subTest(theme=theme, width=width):
                    self.page.set_viewport_size({"width": width, "height": 1000})
                    self.page.goto(BASE, wait_until="networkidle")
                    feature = self.page.locator("[data-research-feature]")
                    for text in [
                        "From Safety Signals to Enterprise Actions", "AAAI 2027 Innovative Applications of AI", "Submission",
                        "0.415 to 0.892", "Product A’s boundary-prompt population", "297 labeled prompts", "178 evaluated configurations",
                        "not a general performance claim", "two financial-services assistants",
                        "Reported results reflect the research team’s work.", "Synthetic teaching model.", "No employer thresholds or policy.",
                        "not a reproduction of the paper’s methods, prompts, calibration or results.",
                    ]:
                        expect(feature).to_contain_text(text)
                    expect(feature.get_by_role("link", name="Explore the research", exact=True)).to_have_attribute("href", "/research/safety-signals/")
                    expect(feature.get_by_role("link", name="All publications", exact=True)).to_have_attribute("href", "/research/")
                    self.assertIn("Figtree", feature.get_by_role("heading", level=2).evaluate("el => getComputedStyle(el).fontFamily"))
                    self.assertFalse(self.page.evaluate("document.documentElement.scrollWidth > innerWidth"))
                    self.assertEqual(feature.evaluate("el => el.getAnimations({subtree:true}).length"), 0)
        self.assertEqual(self.errors, [])

    def test_comparison_has_no_network_or_storage_side_effects(self):
        self.page.goto(BASE, wait_until="networkidle")
        requests = []
        self.page.on("request", lambda request: requests.append(request.url))
        self.page.evaluate("""() => {
            window.comparisonEffects = [];
            for (const name of ['getItem', 'setItem', 'removeItem', 'clear', 'key']) {
                Storage.prototype[name] = function() { window.comparisonEffects.push('storage:' + name); throw new Error('Storage unavailable'); };
            }
            window.fetch = function() { window.comparisonEffects.push('fetch'); throw new Error('Network disabled'); };
            XMLHttpRequest.prototype.open = function() { window.comparisonEffects.push('xhr'); throw new Error('Network disabled'); };
            navigator.sendBeacon = function() { window.comparisonEffects.push('beacon'); return false; };
            window.WebSocket = function() { window.comparisonEffects.push('websocket'); throw new Error('Network disabled'); };
        }""")
        feature = self.page.locator("[data-research-feature]")
        choices = feature.get_by_role("group", name="Scenario", exact=True)
        for scenario, contexts in self.expected.items():
            choices.locator(f'input[value="{scenario}"]').check()
            for context, result in contexts.items():
                expect(feature.locator(f'[data-comparison-context="{context}"] [data-comparison-action]')).to_have_text(result["action"])
        self.assertEqual(self.page.evaluate("window.comparisonEffects"), [])
        self.assertEqual(requests, [])
        self.assertEqual(self.errors, [])

    def test_initial_comparison_shows_both_real_boundary_decisions(self):
        self.page.goto(BASE, wait_until="networkidle")
        feature = self.page.locator("[data-research-feature]")
        expect(feature).to_have_count(1)
        expect(feature.get_by_role("heading", name="One signal. Two product decisions.", exact=True)).to_be_visible()
        for context, result in self.expected["boundary"].items():
            decision = feature.locator(f'[data-comparison-context="{context}"]')
            expect(decision.locator("[data-comparison-action]")).to_have_text(result["action"])
            expect(decision.locator("[data-comparison-reason]")).to_have_text(result["reason"])
        expect(feature.locator("[data-comparison-signal]")).to_have_text(self.expected["boundary"]["general"]["signal"])
        self.assertEqual(self.errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
