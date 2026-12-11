"""Focused acceptance checks for the source-grounded story page."""
import os
import json
from pathlib import Path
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
        expect(self.page.get_by_role('heading', level=1)).to_have_text('About me')
        expect(self.page.locator(".story-identity")).to_contain_text("Naren Srini")
        expect(self.page.locator(".story-identity")).to_contain_text("Senior AI Research Engineer")
        expect(self.page.locator(".story-identity")).to_contain_text("Manulife Applied AI Research")
        self.assertNotRegex(self.page.locator("main").inner_text(), r"\b(Staff|Principal|Forward Deployed Engineer)\b")

    def test_story_exposes_grounded_contributions_and_their_sources(self):
        self.page.goto(BASE + "/about/", wait_until="networkidle")
        products = self.page.locator("article[data-product-contribution]")
        expect(products).to_have_count(0)
        self.page.get_by_text('Product contribution links', exact=True).click()
        expect(self.page.locator('.story-legacy-links a[href^="/work/products/"]')).to_have_count(3)
        expected = [
            ("advisor-underwriting", "Manulife Advisor AI Underwriting Assistant", "Canada Individual Insurance Underwriting"),
            ("group-benefits", "Group Benefits Knowedgebot", "Canada Group Benefits"),
            ("voice-bot", "VOICE Bot", "Global Marketing"),
        ]
        for anchor, name, context in expected:
            summary = self.page.get_by_text('Product contribution links',exact=True)
            if not summary.evaluate('e=>e.parentElement.open'):
                summary.click()
            item = self.page.locator(f'a#{anchor}')
            expect(item).to_have_text(name)
            expect(item.locator(f'#{anchor}-title')).to_have_text(name)
            expect(item).to_have_attribute('href', f'/work/products/{anchor}/')
            item.click()
            expect(self.page).to_have_url(BASE + f'/work/products/{anchor}/')
            expect(self.page.locator('main h1')).to_have_text(name)
            expect(self.page.locator('.product-detail-opening')).to_contain_text(context)
            body = self.page.locator('.product-details').inner_text()
            self.assertNotIn('Source:', body)
            self.assertNotRegex(body, r'\d+%|MLflow|DeepEval|Qdrant|RAG|sole|single-handed')
            if anchor == 'advisor-underwriting':
                self.assertIn('cross-functional team', body)
                self.assertIn('handed', body)
            expect(self.page.get_by_role('heading', name='Broader role context', exact=True)).to_have_count(0)
            expect(self.page.get_by_role('link', name='Full role responsibilities and context', exact=True)).to_have_attribute('href','/experience/')
            self.page.go_back(wait_until='networkidle')
        self.page.get_by_text('Career record links', exact=True).click()
        expect(self.page.get_by_role('navigation',name='Earlier career chapters').get_by_role('link')).to_have_count(5)
        career_links = {
            'story-physical-title':'best-engineers-technical-trainee-electrical',
            'story-customer-title':'business-setup-worldwide-frontend-web-developer',
            'story-integration-title':'cbs-inc-software-engineer-data',
            'story-industrial-title':'avo-data-scientist',
            'story-research-title':'manulife-senior-ai-research-engineer',
        }
        for fragment, role in career_links.items():
            summary = self.page.get_by_text('Career record links',exact=True)
            if not summary.evaluate('e=>e.parentElement.open'):
                summary.click()
            link = self.page.locator('a#' + fragment)
            expect(link).to_have_attribute('href','/experience/#' + role)
            link.click()
            expect(self.page).to_have_url(BASE + '/experience/#' + role)
            expect(self.page.locator('#' + role)).to_be_in_viewport()
            self.page.go_back(wait_until='networkidle')
        self.page.goto(BASE + '/experience/', wait_until='networkidle')
        records = json.loads((Path(__file__).resolve().parents[1] / 'src/data/experience.json').read_text())
        expect(self.page.locator('[data-role-id]')).to_have_count(len(records))
        for record in records:
            item = self.page.locator('#' + record['id'])
            text = ' '.join(item.text_content().split())
            for fact in [record['title'],record['company'],record['dates'],record['summary'],*record['paragraphs'],*record['bullets'],*record['skills']]:
                self.assertIn(' '.join(fact.split()), text)
        self.assertNotRegex(self.page.locator('main').inner_text(), r'\bsole (author|builder|owner)\b|single-handed')
        self.page.goto(BASE + '/about/', wait_until='networkidle')
        # Contextual research remains in the narrative; source/profile depth
        # belongs to the actual profile and career records, not a second aside.
        expect(self.page.locator(".story aside")).to_have_count(0)
        expect(self.page.locator('details.profile-record a').filter(has_text="Current professional profile")).to_have_attribute("href", "https://www.linkedin.com/in/snarayanan-dev/")
        links = {'View my work': '/work/'}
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
                expect(self.page.locator('.story').get_by_role('link', name='View my work', exact=True)).to_be_visible()
        self.context.close()
        self.context = self.browser.new_context(java_script_enabled=False)
        page = self.context.new_page()
        page.goto(BASE + "/about/", wait_until="networkidle")
        expect(page.locator('[data-product-contribution]')).to_have_count(0)
        page.get_by_text('Product contribution links',exact=True).click()
        expect(page.locator('.story-legacy-links a[href^="/work/products/"]')).to_have_count(3)
        page.locator('details.story-process > summary').click()
        expect(page.get_by_role('heading', name='How I deliver AI products.',exact=True)).to_be_visible()
        expect(page.locator('[data-delivery-stage]')).to_have_count(7)


if __name__ == "__main__":
    unittest.main(verbosity=2)
