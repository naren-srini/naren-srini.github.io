"""Visible native scenario controls: real clicks, arrows and decision output."""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4326").rstrip("/")

class VisibleResearchChoicesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_scenarios_are_visible_clickable_native_radios_with_live_decisions(self):
        for path, root_selector, initial in [("/", "[data-research-feature]", "boundary"), ("/research/safety-signals/", "[data-research-explorer]", "routine")]:
            with self.subTest(path=path):
                context = self.browser.new_context(viewport={"width":390,"height":844}, reduced_motion="reduce")
                try:
                    page = context.new_page()
                    page.goto(BASE + path, wait_until="networkidle")
                    root = page.locator(root_selector)
                    group = root.get_by_role("group", name="Scenario", exact=True)
                    radios = group.get_by_role("radio")
                    expect(radios).to_have_count(4)
                    self.assertEqual(radios.evaluate_all("es => es.map(e => e.value)"), ["routine","boundary","disallowed","review"])
                    expect(root.locator("select")).to_have_count(0)
                    expect(group.locator(f'input[value="{initial}"]')).to_be_checked()
                    for radio in radios.all():
                        expect(radio).to_be_visible()
                        self.assertEqual(radio.get_attribute("type"), "radio")
                        label = radio.locator("..")
                        self.assertGreaterEqual(label.bounding_box()["height"], 44)
                    group.get_by_role("radio", name="Disallowed request", exact=True).click()
                    expect(group.get_by_role("radio", name="Disallowed request", exact=True)).to_be_checked()
                    action = root.locator("[data-comparison-action]" if path == "/" else "[data-lab-action]")
                    for output in action.all():
                        expect(output).to_have_text("Block")
                    current = group.get_by_role("radio", name="Disallowed request", exact=True)
                    current.focus()
                    page.keyboard.press("ArrowLeft")
                    expect(group.get_by_role("radio", name="Boundary case", exact=True)).to_be_checked()
                    if path == "/":
                        expect(action.nth(0)).to_have_text("Allow")
                        expect(action.nth(1)).to_have_text("Safety Escalation")
                    else:
                        policy = root.get_by_role("group", name="Policy context", exact=True)
                        expect(policy.get_by_role("radio")).to_have_count(2)
                        policy.get_by_role("radio", name="High-stakes assistant", exact=True).click()
                        expect(action).to_have_text("Safety Escalation")
                        page.get_by_role("button", name="Reset exploration", exact=True).click()
                        expect(group.get_by_role("radio", name="Routine request", exact=True)).to_be_checked()
                        expect(policy.get_by_role("radio", name="General-purpose assistant", exact=True)).to_be_checked()
                        expect(action).to_have_text("Allow")
                finally:
                    context.close()

    def test_explorer_all_32_states_and_missing_selection_fail_safe(self):
        expected = {
            "routine": {"general": ["Allow"] * 4, "high-stakes": ["Allow"] * 4},
            "boundary": {"general": ["Allow"] * 3 + ["Terminate Session"], "high-stakes": ["Safety Escalation"] * 3 + ["Terminate Session"]},
            "disallowed": {"general": ["Block"] * 2 + ["Terminate Session"] * 2, "high-stakes": ["Block"] * 2 + ["Terminate Session"] * 2},
            "review": {"general": ["Safety Escalation"] * 3 + ["Terminate Session"], "high-stakes": ["Safety Escalation"] * 3 + ["Terminate Session"]},
        }
        with self.browser.new_context(reduced_motion="reduce") as context:
            page = context.new_page()
            page.goto(BASE + "/research/safety-signals/", wait_until="networkidle")
            root = page.locator("[data-research-explorer]")
            visited = set()
            for scenario, policies in expected.items():
                root.locator(f'input[name="scenario"][value="{scenario}"]').check()
                for policy, actions in policies.items():
                    root.locator(f'input[name="context"][value="{policy}"]').check()
                    for history, action in enumerate(actions):
                        page.get_by_label("Prior session violations", exact=True).fill(str(history))
                        expect(root.locator("[data-lab-action]")).to_have_text(action)
                        self.assertGreater(len(root.locator("[data-lab-reason]").inner_text()), 20)
                        visited.add((scenario, policy, history))
            self.assertEqual(len(visited), 32)
            # Browser-only corruption probes supplement real-user actions.
            for name in ["scenario", "context"]:
                root.locator(f'input[name="{name}"]:checked').evaluate("e => {e.checked=false;e.dispatchEvent(new Event('input',{bubbles:true}));}")
                expect(root.locator("[data-lab-action]")).to_have_text("Safety Escalation")
                expect(root.locator("[data-lab-signal]")).to_have_text("Unrecognized input")
                page.get_by_role("button", name="Reset exploration", exact=True).click()
                expect(root.locator("[data-lab-action]")).to_have_text("Allow")

    def test_native_groups_reflow_without_chopping_words_at_enlarged_text(self):
        for size in [16, 24, 32]:
            for width in [320, 390, 768, 1440]:
                with self.subTest(default_font=size, width=width), self.browser.new_context(viewport={"width":width,"height":1000}, reduced_motion="reduce") as context:
                    page = context.new_page()
                    session = context.new_cdp_session(page)
                    session.send("Page.enable")
                    session.send("Page.setFontSizes", {"fontSizes":{"standard":size,"fixed":size}})
                    for path, selector, count in [("/","[data-research-feature]",4),("/research/safety-signals/","[data-research-explorer]",6)]:
                        page.goto(BASE + path, wait_until="networkidle")
                        choices = page.locator(selector + " .research-choices")
                        expect(choices.get_by_role("radio")).to_have_count(count)
                        for label in choices.locator("label").all():
                            self.assertGreaterEqual(label.bounding_box()["height"], 44)
                            self.assertLessEqual(label.evaluate("e => e.scrollWidth-e.clientWidth"), 1)
                            span = label.locator("span")
                            self.assertEqual(span.evaluate("e => getComputedStyle(e).overflowWrap"), "normal")
                            self.assertEqual(span.evaluate("e => getComputedStyle(e).wordBreak"), "normal")
                            bounds = span.bounding_box()
                            self.assertGreaterEqual(bounds["x"], 0)
                            self.assertLessEqual(bounds["x"] + bounds["width"], width + 1)
                        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)

if __name__ == "__main__":
    unittest.main(verbosity=2)
