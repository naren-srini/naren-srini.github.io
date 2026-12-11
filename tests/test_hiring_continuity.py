"""Hiring readers get supporting depth without a second pitch or a dead end."""
import json
import os
import unittest
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4326").rstrip("/")
ROOT = Path(__file__).resolve().parents[1]


class HiringContinuityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_about_keeps_full_record_optional_and_closes_after_all_content(self):
        with self.browser.new_context(reduced_motion="reduce") as context:
            page = context.new_page()
            page.goto(BASE + "/about/", wait_until="networkidle")
            record = page.locator("details.profile-record")
            expect(record).to_have_count(1)
            self.assertFalse(record.evaluate("e=>e.open"))
            expect(record.locator("summary")).to_have_text("Full professional profile")
            expect(page.locator(".story .story-back")).to_have_count(0)
            next_steps = page.get_by_role("navigation", name="Profile next steps", exact=True)
            expect(next_steps.get_by_role("link", name="Discuss a role", exact=True)).to_have_attribute("href", "/connect/")
            expect(page.locator(".story aside")).to_have_count(0)
            expect(next_steps.get_by_role("link", name="Explore experience", exact=True)).to_have_attribute("href", "/experience/")
            self.assertGreater(next_steps.bounding_box()["y"], page.locator("#languages").bounding_box()["y"])
            page.goto(BASE + "/story/", wait_until="networkidle")
            expect(page.locator('main a[href="/about/"]')).not_to_have_count(0)

    def test_profile_fragment_reveals_the_native_record_without_javascript(self):
        for enabled in [True, False]:
            with self.subTest(javascript=enabled), self.browser.new_context(java_script_enabled=enabled,reduced_motion="reduce") as context:
                page = context.new_page()
                page.goto(BASE + "/about/", wait_until="networkidle")
                page.locator('.story-contents a[href="#profile"]').click()
                expect(page.locator("details.profile-record")).to_have_attribute("open", "")
                expect(page.locator("#profile")).to_be_visible()
                self.assertTrue(page.url.endswith("#profile"))

    def test_expanded_profile_reflows_with_enlarged_text(self):
        for width in [320, 768, 1440]:
            with self.subTest(width=width), self.browser.new_context(viewport={"width":width,"height":960},reduced_motion="reduce") as context:
                page = context.new_page()
                session = context.new_cdp_session(page)
                session.send("Page.enable")
                session.send("Page.setFontSizes", {"fontSizes":{"standard":32,"fixed":32}})
                page.goto(BASE + "/about/", wait_until="networkidle")
                record = page.locator("details.profile-record")
                record.locator("summary").click()
                expect(record.locator(".prose")).to_be_visible()
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)
                for word in ["Full", "professional", "profile"]:
                    rects = record.locator("summary").evaluate("""(e,word)=>{
                      const text=e.firstChild,start=text.textContent.indexOf(word);
                      const range=document.createRange();range.setStart(text,start);range.setEnd(text,start+word.length);
                      return range.getClientRects().length;
                    }""", word)
                    self.assertEqual(rects, 1, f"Disclosure label fragments inside {word}")

    def test_compact_research_summary_names_the_quantitative_population(self):
        publication = json.loads((ROOT / "src/data/portfolio-archive.json").read_text())["publications"][0]
        with self.browser.new_context() as context:
            page=context.new_page();page.goto(BASE+"/research/",wait_until="networkidle")
            summary=page.locator('[data-publication]').first.locator('.entry-intro').inner_text()
            self.assertIn(publication['summary'],summary)
            page.get_by_role('link', name='Explore the research case', exact=True).click()
            scope=page.locator('#results-scope').inner_text()
            self.assertIn('Product A',scope)
            self.assertIn('boundary-case population',scope)
            evidence=page.locator('#evidence').inner_text()
            self.assertIn('Product B feedback',evidence)
            self.assertIn('complementary evidence',evidence)

    def test_research_credits_collaboration_and_offers_a_role_conversation(self):
        publication = json.loads((ROOT / "src/data/portfolio-archive.json").read_text())["publications"][0]
        with self.browser.new_context(reduced_motion="reduce") as context:
            page = context.new_page()
            page.goto(BASE + "/research/safety-signals/", wait_until="networkidle")
            attribution = page.locator("[data-research-collaboration]")
            expect(attribution).to_have_count(1)
            for author in publication["authors"]:
                expect(attribution).to_contain_text(author["name"])
            self.assertIn("team", attribution.text_content())
            expect(page.locator(".rcase-next").get_by_role("link", name="Discuss a role", exact=True)).to_have_attribute("href", "/connect/")
            expect(page.locator(".rcase-next").get_by_role("link", name="Back to research", exact=True)).to_have_attribute("href", "/research/")
            expect(page.get_by_role("definition").filter(has_text="Submission")).to_have_count(1)


if __name__ == "__main__":
    unittest.main()
