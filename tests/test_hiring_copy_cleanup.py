"""Remove reading instructions without losing Naren's evidence or full records."""
import json
import os
import unittest
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4326").rstrip("/")
ROOT = Path(__file__).resolve().parents[1]
APPROVED_BIO = (
    "I turn complex business challenges into AI products people can trust and teams can build on. "
    "At Manulife Applied AI Research, I combine technical direction with hands-on engineering to bring ideas from exploration into production. "
    "I start with the problem and the people it affects, and measure success by the value a product delivers beyond launch."
)


class HiringCopyCleanupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_narrative_routes_omit_rejected_scaffolding_without_a_replacement_aside(self):
        rejected = [
            "For an external record, see Professional experience.",
            "My full professional background and education are available in my profile.",
            "More about my background.",
            "without inferred proficiency ratings.",
            "Start with a problem worth understanding.",
        ]
        with self.browser.new_context(reduced_motion="reduce") as context:
            page = context.new_page()
            for path in ["/", "/about/", "/story/"]:
                with self.subTest(path=path):
                    page.goto(BASE + path, wait_until="networkidle")
                    text = " ".join(page.locator("main").text_content().split())
                    for phrase in rejected:
                        self.assertNotIn(phrase, text)
                    expect(page.locator(".story aside")).to_have_count(0)

    def test_home_about_work_path_preserves_bio_native_depth_and_real_records(self):
        profile = json.loads((ROOT / "src/data/profile.json").read_text())
        career = json.loads((ROOT / "src/data/experience.json").read_text())
        norm = lambda text: " ".join(text.split())
        for enabled in [True, False]:
            with self.subTest(javascript=enabled), self.browser.new_context(java_script_enabled=enabled, reduced_motion="reduce") as context:
                page = context.new_page()
                page.goto(BASE + "/", wait_until="networkidle")
                expect(page.locator(".product-bio")).to_have_text(APPROVED_BIO)
                page.get_by_role("link", name="About me", exact=True).click()
                record = page.locator("details.profile-record")
                expect(record.locator("summary")).to_have_text("Full professional profile")
                self.assertFalse(record.evaluate("node => node.open"))
                record.locator("summary").click()
                text = norm(record.text_content())
                for paragraph in profile["about"] + profile["focus"] + profile["background"]:
                    self.assertIn(norm(paragraph), text)
                expect(record.get_by_role("link", name="Current professional profile", exact=True)).to_have_attribute("href", profile["source"])
                education = page.locator("[data-education]")
                expect(education).to_have_count(len(profile["education"]))
                for index, item in enumerate(profile["education"]):
                    text = norm(education.nth(index).text_content())
                    for value in [item["institution"], item["degree"], item["dates"], item["grade"], item["description"], *item["activities"]]:
                        self.assertIn(norm(value), text)
                expect(page.locator(".story-action[href='/research/safety-signals/']")).to_have_count(1)
                page.get_by_role("navigation", name="Main navigation", exact=True).get_by_role("link", name="Work", exact=True).click()
                expect(page.locator("main h1")).to_have_text("Work")
                expect(page.locator("[data-product-preview]")).to_have_count(3)
                page.get_by_role("navigation", name="Main navigation", exact=True).get_by_role("link", name="Experience", exact=True).click()
                roles = page.locator("[data-role-id]")
                expect(roles).to_have_count(len(career))
                for role in career:
                    text = norm(page.locator(f'[data-role-id="{role["id"]}"]').text_content())
                    for value in [role["title"], role["company"], role["dates"], role["summary"], *role["paragraphs"], *role["bullets"], *role["skills"]]:
                        self.assertIn(norm(value), text)
                expect(page.get_by_role("link", name="Professional experience", exact=True)).to_have_attribute("href", career[0]["links"][0]["url"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
