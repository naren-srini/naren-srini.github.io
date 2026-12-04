"""Audience-flow contracts: accurate promises before a hiring reader clicks."""
import os
import re
import unittest
from playwright.sync_api import sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")


class ContentFlowTests(unittest.TestCase):
    def test_research_introduces_current_ai_work_before_earlier_research(self):
        with sync_playwright() as runtime:
            browser = runtime.chromium.launch(channel="chrome", headless=True)
            try:
                page = browser.new_page()
                page.goto(BASE + "/research/", wait_until="networkidle")
                intro = page.locator("main .page-opening > p").text_content()
                self.assertIn("Responsible AI", intro)
                self.assertIn("renewable", intro.lower())
                self.assertLess(intro.index("Responsible AI"), intro.lower().index("renewable"))
                self.assertRegex(intro.lower(), r"\b(earlier|previous|foundation|foundations)\b")
            finally:
                browser.close()

    def test_role_overviews_do_not_promise_unsupported_case_studies(self):
        with sync_playwright() as runtime:
            browser = runtime.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(reduced_motion="reduce")
            page = context.new_page()
            try:
                for path, selector in [("/work/", "main"), ("/", 'main a[href="/work/evaluation-observability/"]')]:
                    with self.subTest(path=path):
                        response = page.goto(BASE + path, wait_until="networkidle")
                        self.assertEqual(response.status, 200)
                        matches = page.locator(selector)
                        self.assertGreater(matches.count(), 0)
                        self.assertNotRegex(" ".join(matches.all_text_contents()), re.compile(r"\bcase stud(?:y|ies)\b", re.I))
                page.goto(BASE + "/work/", wait_until="networkidle")
                self.assertNotRegex(page.locator('meta[name="description"]').get_attribute("content"), re.compile(r"\bcase stud(?:y|ies)\b", re.I))
            finally:
                context.close()
                browser.close()


if __name__ == "__main__":
    unittest.main()
