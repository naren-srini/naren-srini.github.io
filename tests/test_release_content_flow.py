"""Approved release bio and evidence-first primary reading flow."""
import json
import os
import re
from pathlib import Path
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
BIO_PARAGRAPHS = json.loads(
    (Path(__file__).parent / "fixtures/homepage-bio.json").read_text()
)["paragraphs"]


class ReleaseContentFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def setUp(self):
        self.context = self.browser.new_context(
            viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"
        )
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))

    def tearDown(self):
        self.context.close()

    def test_exact_approved_bio_has_three_paragraphs_between_thesis_and_role(self):
        response = self.page.goto(BASE + "/", wait_until="networkidle")
        self.assertEqual(response.status, 200)
        expect(self.page.locator('.product-bio')).to_have_count(0)
        expect(self.page.locator('.role-line')).to_have_text('Senior AI Research Engineer · Manulife Applied AI Research · Greater Toronto Area, Canada')
        self.page.get_by_role('link', name='About me', exact=True).click()
        expect(self.page).to_have_url(BASE + '/about/')
        bio = self.page.locator('[data-approved-bio]')
        expect(bio).to_have_count(1)
        expect(bio.locator(":scope > p")).to_have_count(3)
        expect(bio.locator(":scope > p")).to_have_text(BIO_PARAGRAPHS)
        expect(bio.locator("br")).to_have_count(0)
        expect(self.page.locator('.story-identity')).to_contain_text('Senior AI Research Engineer')
        expect(bio).to_be_visible()
        self.assertEqual(self.errors, [])

    def test_delivery_has_no_rejected_process_footer_or_replacement_framing(self):
        self.page.goto(BASE + '/about/', wait_until='networkidle')
        self.page.locator('details.story-process > summary').click()
        expect(self.page.locator('[data-delivery-stage]')).to_have_count(7)
        expect(self.page.locator(".delivery-note")).to_have_count(0)
        expect(self.page.locator(".delivery-journey .section-heading > p")).to_have_count(0)
        copy = self.page.locator("main").inner_text()
        self.assertNotIn("These stages are a way to explore the work", copy)
        self.assertNotIn("not a rigid sequence", copy)
        self.assertNotIn("Feedback and evaluation continually inform", copy)
        self.assertEqual(self.errors, [])

    def test_home_omits_the_generic_mentoring_closing_slogan(self):
        self.page.goto(BASE + "/", wait_until="networkidle")
        expect(self.page.locator(".personal-bridge")).to_have_count(1)
        expect(self.page.locator(".personal-bridge")).not_to_contain_text(
            "Building well includes helping other people build."
        )

    def test_home_places_research_evidence_before_the_complete_delivery_journey(self):
        self.page.goto(BASE + "/", wait_until="networkidle")
        order = self.page.locator("#selected-work, #research-feature, #how-i-work").evaluate_all(
            "nodes => nodes.map(node => node.id)"
        )
        self.assertEqual(order, ["selected-work", "research-feature", "how-i-work"])
        expect(self.page.locator('.product-intro-copy')).to_have_count(1)
        expect(self.page.locator('[data-delivery-stage], [data-delivery-link]')).to_have_count(0)
        self.page.locator('details.legacy-delivery-links > summary').click()
        self.page.locator('a[href="/about/#delivery-discover"]').click()
        expect(self.page.locator('details.story-process')).to_have_attribute('open','')
        expect(self.page.locator('[data-delivery-stage]')).to_have_count(7)
        expect(self.page.locator('[data-delivery-link]')).to_have_count(7)
        self.assertEqual(self.errors, [])

    def test_product_overviews_only_show_a_separate_delivery_section_when_documented(self):
        source = (Path(__file__).resolve().parents[1] / 'src/data/product-practice.ts').read_text()
        boundaries = re.findall(r'sourceBoundary:\s*"([^"]+)"', source)
        self.assertEqual(len(boundaries),3)
        for slug in ["advisor-underwriting", "group-benefits", "voice-bot"]:
            with self.subTest(product=slug):
                self.page.goto(BASE + f"/work/products/{slug}/", wait_until="networkidle")
                delivery = self.page.locator("main").get_by_role("heading", name="Delivery", exact=True)
                expect(delivery).to_have_count(1 if slug == "advisor-underwriting" else 0)
                expect(self.page.get_by_role('heading', name='Broader role context', exact=True)).to_have_count(0)
                expect(self.page.get_by_role('link', name='Full role responsibilities and context', exact=True)).to_have_attribute('href','/experience/')
                expect(self.page.get_by_role("heading", name="Scope of this overview", exact=True)).to_have_count(1)
                body = self.page.locator(".product-details").inner_text()
                self.assertNotIn('The role responsibilities above',body)
                index = ['advisor-underwriting','group-benefits','voice-bot'].index(slug)
                self.assertIn(re.sub(r'^The role responsibilities above[^.]*\.\s*', '', boundaries[index]),body)
                self.assertNotRegex(body, r"\d+%|MLflow|DeepEval|Qdrant")
        self.assertEqual(self.errors, [])

    def test_home_native_jumps_and_quick_view_survive_evidence_first_order(self):
        self.page.goto(BASE + "/", wait_until="networkidle")
        self.page.locator('#research-feature').get_by_role('link', name='Explore the research',exact=True).click()
        expect(self.page).to_have_url(BASE + '/research/safety-signals/')
        expect(self.page.locator('[data-research-explorer]')).to_have_attribute('data-initialized','true')
        self.page.goto(BASE + '/about/', wait_until='networkidle')
        self.page.locator('details.story-process > summary').click()
        link = self.page.locator('[data-delivery-link="handover"]')
        link.focus()
        self.page.keyboard.press("Enter")
        expect(self.page).to_have_url(BASE + '/about/#delivery-handover')
        expect(link).to_have_attribute("aria-current", "step")
        expect(self.page.locator("#delivery-handover")).to_be_in_viewport()
        self.page.goto(BASE + '/',wait_until='networkidle')
        self.page.get_by_role("link", name="Explore VOICE Bot", exact=True).click()
        dialog = self.page.get_by_role("dialog", name="VOICE Bot", exact=True)
        expect(dialog).to_be_visible()
        self.assertTrue(dialog.evaluate("el => el.matches(':modal')"))
        self.page.keyboard.press("Escape")
        expect(dialog).not_to_be_visible()
        self.assertEqual(self.errors, [])

    def test_all_six_primary_routes_keep_core_reading_without_javascript(self):
        routes = ["/", "/about/", "/story/", "/work/products/advisor-underwriting/",
                  "/work/products/group-benefits/", "/work/products/voice-bot/"]
        with self.browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844}) as context:
            page = context.new_page()
            for route in routes:
                with self.subTest(route=route):
                    response = page.goto(BASE + route, wait_until="load")
                    self.assertEqual(response.status, 200)
                    expect(page.locator("main h1")).to_have_count(1)
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 390)
                    if route == "/":
                        expect(page.locator('.product-bio, [data-delivery-stage], [data-research-feature]')).to_have_count(0)
                        expect(page.locator('#research-feature a[href="/research/safety-signals/"]')).to_have_count(1)
                        expect(page.locator('a[href="/about/#practice"]')).to_have_count(1)
                        page.locator('details.legacy-delivery-links > summary').click()
                        expect(page.locator('a[href^="/about/#delivery-"]')).to_have_count(7)
                        page.get_by_role("link", name="Explore VOICE Bot", exact=True).click()
                        expect(page).to_have_url(BASE + "/work/products/voice-bot/")
                    elif route in ["/about/", "/story/"]:
                        expect(page.locator('[data-approved-bio] > p')).to_have_text(BIO_PARAGRAPHS)
                        expect(page.locator('[data-product-contribution]')).to_have_count(0)
                        page.get_by_text('Product contribution links', exact=True).click()
                        expect(page.locator('.story-legacy-links a[href^="/work/products/"]')).to_have_count(3)
                        page.locator('details.story-process > summary').click()
                        expect(page.locator('[data-delivery-stage]')).to_have_count(7)

    def test_bio_reflows_with_readable_relative_type_in_both_themes(self):
        for scheme in ["light", "dark"]:
            for width in [320, 390, 768, 1440]:
                with self.subTest(scheme=scheme, width=width), self.browser.new_context(
                    viewport={"width": width, "height": 1000}, color_scheme=scheme, reduced_motion="reduce"
                ) as context:
                    page = context.new_page()
                    page.goto(BASE + '/about/', wait_until='networkidle')
                    expect(page.locator('[data-approved-bio] > p')).to_have_text(BIO_PARAGRAPHS)
                    metrics = page.locator('[data-approved-bio]').evaluate("""el => {
                        const s=getComputedStyle(el), r=el.getBoundingClientRect();
                        return {font:parseFloat(s.fontSize), leading:parseFloat(s.lineHeight),
                            width:r.width, max:parseFloat(s.maxWidth), right:r.right};
                    }""")
                    self.assertGreaterEqual(metrics["font"], 16)
                    self.assertGreaterEqual(metrics["leading"] / metrics["font"], 1.65)
                    self.assertLessEqual(metrics["width"], metrics["max"] + 1)
                    self.assertLessEqual(metrics["right"], width)
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
        css = (Path(__file__).resolve().parents[1] / 'src/styles/story.css').read_text()
        self.assertIn('max-width: 72ch', css)
        self.assertIn('font-size: 1rem', css)


if __name__ == "__main__":
    unittest.main(verbosity=2)
