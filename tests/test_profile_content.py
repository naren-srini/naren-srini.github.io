import os
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:4322')

class ProfileContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel='chrome', headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 1000})
        self.page = self.context.new_page()

    def tearDown(self):
        self.context.close()

    def test_expanded_pages_remain_readable_on_narrow_and_intermediate_screens(self):
        for width in [320, 390, 756, 1100, 1440]:
            self.page.set_viewport_size({'width': width, 'height': 900})
            for path in ['/research/', '/experience/', '/projects/', '/community/', '/credentials/', '/about/']:
                with self.subTest(width=width, path=path):
                    self.page.goto(BASE + path, wait_until='networkidle')
                    self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth - innerWidth'), 1)
                    # Scope application content: Playwright also pierces Astro dev-toolbar shadow roots.
                    self.assertEqual(self.page.locator('main h1').count(), 1)

    def test_all_structured_source_details_are_present_in_rendered_pages(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        data = json.loads((root / 'src/data/portfolio-archive.json').read_text())
        for key, path, selector in [('projects', '/projects/', '[data-project]'), ('volunteering', '/community/', '[data-volunteer]'), ('recommendations', '/community/', '[data-recommendation]')]:
            self.page.goto(BASE + path, wait_until='networkidle')
            elements = self.page.locator(selector)
            self.assertEqual(elements.count(), len(data[key]))
            for index, record in enumerate(data[key]):
                rendered = elements.nth(index).text_content()
                for paragraph in record['paragraphs']:
                    with self.subTest(section=key, id=record['id']):
                        self.assertIn(' '.join(paragraph.split()), ' '.join(rendered.split()))

    def test_expanded_profile_is_searchable(self):
        self.page.goto(BASE + '/search/', wait_until='networkidle')
        self.page.get_by_label('Search public work', exact=True).fill('HarmBench')
        self.page.get_by_role('button', name='Search', exact=True).click()
        expect(self.page.locator('#search-results').get_by_role('link', name='Research & publications', exact=True)).to_be_visible()

    def test_search_fallback_covers_new_profile_sections(self):
        self.page.route('**/pagefind/**', lambda route: route.abort())
        self.page.goto(BASE + '/search/', wait_until='networkidle')
        self.page.get_by_label('Search public work', exact=True).fill('HarmBench')
        self.page.get_by_role('button', name='Search', exact=True).click()
        expect(self.page.locator('#search-results').get_by_role('link', name='Research & publications', exact=True)).to_be_visible()

    def test_community_preserves_six_roles_and_eight_visible_recommendations(self):
        response = self.page.goto(BASE + '/community/', wait_until='networkidle')
        self.assertEqual(response.status, 200)
        expect(self.page.locator('[data-volunteer]')).to_have_count(6)
        expect(self.page.locator('[data-recommendation]')).to_have_count(8)
        text = self.page.locator('main').text_content()
        for name in ['AI4Good Lab', 'GitHub', 'City of Toronto', 'Mozilla', 'Rotaract', 'EEE Students Association', 'Remi Ojo', 'Andrew Freeman', 'Christoffer Cabello', 'Tharun Muthuswamy', 'Abhi Govindan', 'Arnab Sarkar', 'Nitin Revankar', 'Madhav Joshi']:
            self.assertIn(name, text)
        self.assertNotIn('Mohanasundar', text)
        self.assertIn('His overall fondness for knowledge', text)
        self.assertIn('senior to Narayanan but didn’t manage Narayanan directly', text)
        item = self.page.locator('[data-recommendation]').first
        item.locator('summary').click()
        expect(item.get_by_text('Additionally, Naren made significant contributions', exact=False)).to_be_visible()

    def test_project_archive_contains_all_ten_projects_and_full_details(self):
        response = self.page.goto(BASE + '/projects/', wait_until='networkidle')
        self.assertEqual(response.status, 200)
        expect(self.page.locator('[data-project]')).to_have_count(10)
        first = self.page.locator('[data-project]').first
        first.locator('summary').click()
        expect(first.get_by_text('Keywords—', exact=False)).to_be_visible()
        text = self.page.locator('main').text_content()
        for fragment in ['5G VANET', 'Harmful Algae Bloom', 'Arduino', 'ATmega8', 'LabVIEW', 'AICTE', 'Associated with', 'Sanjay', 'Vighnesh']:
            self.assertIn(fragment, text)
        self.assertEqual(self.page.locator('[data-project] a[href*="github.com/naren-srini/naren9997/"]').count(), 3)

    def test_publications_show_all_three_and_preserve_submission_status(self):
        response = self.page.goto(BASE + '/research/', wait_until='networkidle')
        self.assertEqual(response.status, 200)
        expect(self.page.locator('[data-publication]')).to_have_count(3)
        submitted = self.page.locator('[data-publication]').first
        expect(submitted.locator('.publication-status')).to_have_text('Submission')
        text = submitted.text_content()
        for fragment in ['297', '178', 'Five-fold', 'Product A', '0.4150', '0.8920']:
            self.assertIn(fragment, text)
        self.assertGreater(self.page.locator('.katex').count(), 0)
        expect(self.page.get_by_role('link', name='Read publication', exact=True)).to_have_count(2)

    def test_home_features_specific_research_and_engineering_evidence(self):
        self.page.goto(BASE, wait_until='networkidle')
        text = self.page.locator('main').text_content()
        for fragment in ['Small Language Models', 'Responsible AI', 'Safety signals. Product decisions.', '297', '0.415', '0.892', 'Submission', 'AI4Good']:
            self.assertIn(fragment, text)
        expect(self.page.get_by_role('link', name='Explore the research', exact=True)).to_have_attribute('href', '/research/safety-signals/')
        self.assertNotIn('not unsupported impact claims', text)

    def test_credentials_preserve_completion_expiry_courses_and_award(self):
        response = self.page.goto(BASE + '/credentials/', wait_until='networkidle')
        self.assertEqual(response.status, 200)
        expect(self.page.locator('[data-credential]')).to_have_count(20)
        expect(self.page.locator('[data-course]')).to_have_count(15)
        text = self.page.locator('main').text_content()
        for fragment in ['LangChain for LLM Application Development', 'Multi AI Agent Systems with crewAI', 'Expired', 'Jan 2025', 'IELTS - Academic', 'Walmart Shining Star', 'ELEC 8330']:
            self.assertIn(fragment, text)
        self.assertNotIn('Credential ID', text)

    def test_about_preserves_biography_education_languages_and_top_skills(self):
        self.page.goto(BASE + '/about/', wait_until='networkidle')
        text = self.page.locator('main').text_content()
        for fragment in ['I didn’t begin my career in Generative AI.', 'Small Language Models', 'Subject Matter Expert', 'pilot', 'electrical, electronics, and computer engineering', 'Master of Engineering', '3.7', 'First Class', 'Department Second Rank Holder', 'Data Engineering', 'Kannada', 'Full professional proficiency', 'Science and Technology']:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, text)
        expect(self.page.locator('[data-education]')).to_have_count(2)
        expect(self.page.locator('[data-language]')).to_have_count(7)

    def test_complete_career_is_rendered_with_contextual_metrics(self):
        response = self.page.goto(BASE + '/experience/', wait_until='networkidle')
        self.assertEqual(response.status, 200)
        expect(self.page.get_by_role('heading', name='Experience', exact=True)).to_be_visible()
        expect(self.page.locator('[data-role-id]')).to_have_count(13)
        ai = self.page.locator('[data-role-id="manulife-ai-engineer"]')
        self.assertIn('20%', ai.text_content())
        self.assertIn('over 10%', ai.text_content())
        self.assertIn('more than 30%', ai.text_content())
        avo = self.page.locator('[data-role-id="avo-data-scientist"]')
        self.assertIn('above 92%', avo.text_content())
        self.assertIn('80%', avo.text_content())
        self.assertIn('$2 million', avo.text_content())
        self.assertIn('10%', avo.text_content())
        expect(self.page.get_by_role('link', name='LinkedIn experience', exact=True)).to_have_attribute('href', 'https://www.linkedin.com/in/snarayanan-dev/details/experience/')

if __name__ == '__main__':
    unittest.main(verbosity=2)
