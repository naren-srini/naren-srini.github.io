"""The supplied arXiv record is linked without implying venue acceptance."""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
ARXIV = "https://arxiv.org/abs/2612.08332"
TITLE = "From Safety Signals to Enterprise Actions: A Deployed Responsible AI Policy-Decision Layer and Guardrail Calibration Method"

class PublicationLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_publication_entry_links_the_exact_arxiv_record(self):
        with self.browser.new_context(reduced_motion="reduce") as context:
            page = context.new_page()
            page.goto(BASE + "/research/", wait_until="networkidle")
            record = page.locator("[data-publication]").filter(has=page.get_by_role("heading", name=TITLE, exact=True))
            expect(record).to_have_count(1)
            expect(record.get_by_role("link", name="Read publication", exact=True)).to_have_attribute("href", ARXIV)
            expect(record.locator(".publication-status")).to_have_text("Submission")
            expect(record).not_to_contain_text("Full paper not publicly linked.")

    def test_home_and_case_offer_the_preprint_without_stale_unavailable_copy(self):
        with self.browser.new_context(reduced_motion="reduce") as context:
            page = context.new_page()
            for route in ["/", "/research/safety-signals/"]:
                with self.subTest(route=route):
                    page.goto(BASE + route, wait_until="networkidle")
                    link = page.get_by_role("link", name="Read preprint on arXiv", exact=True)
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("href", ARXIV)
                    link.scroll_into_view_if_needed()
                    expect(link).to_be_visible()
                    if route != "/":
                        expect(page.locator("main")).not_to_contain_text("A full paper PDF and implementation are not linked here.")
                        expect(page.locator("main")).to_contain_text("not an accepted paper")

    def test_explorer_research_details_use_the_public_paper(self):
        with self.browser.new_context(reduced_motion="reduce", java_script_enabled=False) as context:
            page = context.new_page()
            page.goto(BASE + "/research/safety-signals/", wait_until="networkidle")
            link = page.locator("[data-research-explorer]").get_by_role("link", name="Research details", exact=True)
            expect(link).to_have_attribute("href", ARXIV)

if __name__ == "__main__":
    unittest.main()
