"""Focused research-case acceptance test against the task-owned Astro server.

Run: ~/.hermes/tools/frontend-playwright/bin/python tests/test_research_case.py -v
"""

import os
import unittest

from playwright.sync_api import expect, sync_playwright


class ResearchCaseTest(unittest.TestCase):
    def test_case_connects_reported_evidence_to_the_illustrative_explorer(self):
        base_url = os.environ.get("PORTFOLIO_URL", os.environ.get("PORTFOLIO_BASE_URL", "http://127.0.0.1:4324"))
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            try:
                response = page.goto(
                    f"{base_url.rstrip('/')}/research/safety-signals/",
                    wait_until="networkidle",
                )
                self.assertIsNotNone(response)
                self.assertEqual(response.status, 200, "Research case route must exist")
                expect(page.get_by_role("heading", level=1)).to_have_text(
                    "From safety signals to product decisions."
                )
                main = page.locator("main")
                expect(main.get_by_text("Submission", exact=True)).to_be_visible()
                expect(main.get_by_text("AAAI 2027 Innovative Applications of AI", exact=True)).to_be_visible()
                expect(main.get_by_text("Sep 18, 2026", exact=True)).to_be_visible()
                expect(main.get_by_text(
                    "From Safety Signals to Enterprise Actions: A Deployed Responsible AI Policy-Decision Layer and Guardrail Calibration Method",
                    exact=True,
                )).to_be_visible()
                table = main.get_by_role("table", name="Reported Product A boundary-case results")
                expect(table.get_by_role("row", name="Macro-F1 0.4150 0.8920", exact=True)).to_be_visible()
                expect(table.get_by_role("row", name="Accuracy 0.6498 0.8923", exact=True)).to_be_visible()
                expect(main.locator("#results-scope")).to_contain_text("not general performance")
                expect(main.get_by_role("heading", level=2, name="From signal to decision.", exact=True)).to_be_visible()
                explorer = main.locator("[data-research-explorer]")
                expect(explorer).to_have_count(1)
                expect(explorer).to_have_attribute("data-initialized", "true")
                expect(explorer.get_by_role("group", name="Scenario", exact=True).get_by_role("radio", name="Routine request", exact=True)).to_be_checked()
                expect(explorer.get_by_role("group", name="Policy context", exact=True).get_by_role("radio", name="General-purpose assistant", exact=True)).to_be_checked()
                expect(explorer.get_by_label("Prior session violations", exact=True)).to_have_value("0")
                expect(explorer.get_by_role("status")).to_have_text("Allow")
                self.assertEqual(explorer.get_by_role("group", name="Scenario", exact=True).get_attribute("aria-describedby"), "policy-explorer-scenario-note")
                abstract = main.locator("details#abstract")
                abstract.locator("summary").click()
                expect(abstract).to_contain_text("178 unique configurations")
                expect(abstract.locator(".katex")).to_have_count(4)
                expect(main.get_by_role("link", name="Research record", exact=True)).to_have_attribute("href", "https://www.linkedin.com/in/snarayanan-dev/")
                for name, href in [
                    ("Back to research", "/research/"),
                ]:
                    expect(main.get_by_role("link", name=name, exact=True)).to_have_attribute("href", href)
                self.assertEqual(errors, [], "Case page should not produce browser errors")
            finally:
                context.close()
                browser.close()


if __name__ == "__main__":
    unittest.main()
