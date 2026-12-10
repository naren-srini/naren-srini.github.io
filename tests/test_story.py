"""Focused acceptance checks for the source-grounded story page."""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4324").rstrip("/")


class StoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1440, "height": 1000})
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)

    def tearDown(self):
        self.context.close()

    def test_story_opens_with_personal_thesis_and_formal_role(self):
        response = self.page.goto(BASE + "/about/", wait_until="networkidle")
        self.assertEqual(response.status, 200)
        expect(self.page.get_by_role("heading", level=1)).to_have_text("I think about the whole product.")
        expect(self.page.locator(".story-identity")).to_contain_text("Naren Srini")
        expect(self.page.locator(".story-identity")).to_contain_text("Senior AI Research Engineer")
        expect(self.page.locator(".story-identity")).to_contain_text("Manulife Applied AI Research")
        self.assertNotRegex(self.page.locator("main").inner_text(), r"\b(Staff|Principal|Forward Deployed Engineer)\b")

    def test_story_exposes_grounded_contributions_and_their_sources(self):
        self.page.goto(BASE + "/about/", wait_until="networkidle")
        products = self.page.locator("article[data-product-contribution]")
        expect(products).to_have_count(3)
        expected = [
            ("advisor-underwriting", "Manulife Advisor AI Underwriting Assistant", "Canada Individual Insurance Underwriting"),
            ("group-benefits", "Group Benefits Knowedgebot", "Canada Group Benefits"),
            ("voice-bot", "VOICE Bot", "Global Marketing"),
        ]
        for anchor, name, context in expected:
            item = self.page.locator(f"article#{anchor}")
            expect(item.get_by_role("heading", level=3)).to_have_text(name)
            expect(item).to_contain_text(context)
            expect(item.locator("[data-product-contribution-text]")).not_to_be_empty()
            self.assertNotIn("Source:", item.inner_text())
            self.assertNotRegex(item.inner_text(), r"\d+%|MLflow|DeepEval|Qdrant|RAG|sole|single-handed")
        expect(self.page.locator("#advisor-underwriting")).to_contain_text("cross-functional team")
        expect(self.page.locator("#advisor-underwriting")).to_contain_text("handed")
        expect(self.page.locator("#products")).to_contain_text("not product-specific")
        main = self.page.locator(".story").inner_text()
        for evidence in ["Forge", "Best Engineers", "Business Setup Worldwide", "CBS Japan", "@Assist", "overlap", "RabbitMQ", "TypeScript", "AVO", "Qdrant", "XGBoost", "Prophet", "Monte Carlo", "MLflow 3+", "OpenTelemetry", "DeepEval", "Responsible AI", "architecture", "handover"]:
            self.assertIn(evidence, main)
        self.assertNotRegex(main, r"\bsole (author|builder|owner)\b|single-handed")
        # The rejected source/profile aside accounted for the former word floor.
        # Keep the substantive narrative (831 words) without filler to hit 850.
        self.assertGreaterEqual(len(main.split()), 800)
        self.assertLessEqual(len(main.split()), 1200)
        # Contextual research remains in the narrative; source/profile depth
        # belongs to the actual profile and career records, not a second aside.
        expect(self.page.locator(".story aside")).to_have_count(0)
        expect(self.page.locator('details.profile-record a').filter(has_text="Current professional profile")).to_have_attribute("href", "https://www.linkedin.com/in/snarayanan-dev/")
        links = {
            "Explore the research": "/research/safety-signals/",
        }
        for label, href in links.items():
            expect(self.page.locator(".story").get_by_role("link", name=label, exact=True)).to_have_attribute("href", href)
        expect(self.page.get_by_role("navigation", name="Profile next steps").get_by_role("link", name="Discuss a role", exact=True)).to_have_attribute("href", "/connect/")

    def test_story_reading_layout_adapts_without_hidden_content(self):
        self.page.goto(BASE + "/about/", wait_until="networkidle")
        for theme in ("light", "dark"):
            self.page.evaluate("theme => document.documentElement.dataset.theme = theme", theme)
            for width in (320, 768, 1440):
                self.page.set_viewport_size({"width": width, "height": 1000})
                heading = self.page.locator(".story h1")
                self.assertGreaterEqual(float(heading.evaluate("node => getComputedStyle(node).fontSize").removesuffix("px")), 44)
                self.assertTrue(self.page.locator(".story").evaluate("node => node.scrollWidth <= node.clientWidth"))
                expect(self.page.locator(".story").get_by_role("link", name="Explore the research", exact=True)).to_be_visible()
        self.context.close()
        self.context = self.browser.new_context(java_script_enabled=False)
        page = self.context.new_page()
        page.goto(BASE + "/about/", wait_until="networkidle")
        expect(page.locator("[data-product-contribution]")).to_have_count(3)
        expect(page.get_by_role("heading", name="A handover is part of the product.")).to_be_visible()


if __name__ == "__main__":
    unittest.main(verbosity=2)
