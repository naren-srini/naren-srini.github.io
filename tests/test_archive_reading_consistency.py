"""Cross-page opening geometry and original archive reading in real Chrome.

Run against the source preview with PORTFOLIO_URL=http://127.0.0.1:4326.
Browser font preference checks use CDP, not an injected author-size override.
"""
import json
import os
import unittest
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4326").rstrip("/")
OVERVIEWS = (
    "/work/agentic-systems/",
    "/work/evaluation-observability/",
    "/work/research-to-production/",
)


class ArchiveReadingConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    @contextmanager
    def reading_page(self, width, javascript=True, default_font=16):
        with self.browser.new_context(
            viewport={"width": width, "height": 960},
            java_script_enabled=javascript,
            reduced_motion="reduce",
        ) as context:
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            session = context.new_cdp_session(page)
            session.send("Page.enable")
            session.send("Page.setFontSizes", {
                "fontSizes": {"standard": default_font, "fixed": default_font}
            })
            # Calibrate the actual browser preference independently of site CSS.
            page.set_content('<p style="font-size:medium">Reader preference probe</p>')
            self.assertEqual(page.locator("p").evaluate(
                "e=>parseFloat(getComputedStyle(e).fontSize)"), default_font)
            yield page
            self.assertEqual(errors, [], "Unexpected page errors")

    def visit(self, page, path):
        response = page.goto(BASE + path, wait_until="networkidle")
        self.assertEqual(response.status, 200, path)
        page.evaluate("document.fonts.ready")
        expect(page.locator("main h1")).to_have_count(1)

    def test_overview_heading_opens_at_the_standard_content_edge(self):
        for width, javascript, default_font in (
            (1440, True, 16), (390, True, 16), (320, True, 16),
            (390, False, 16), (320, False, 24),
        ):
            with self.reading_page(width, javascript, default_font) as page:
                self.visit(page, "/work/")
                standard = page.locator(".page-opening").evaluate("""e=>{
                    const h=e.querySelector('h1'), s=getComputedStyle(e);
                    return h.getBoundingClientRect().top-e.getBoundingClientRect().top-parseFloat(s.paddingTop);
                }""")
                self.assertAlmostEqual(standard, 0, delta=.5)
                for path in OVERVIEWS:
                    with self.subTest(path=path, width=width, javascript=javascript, default_font=default_font):
                        self.visit(page, path)
                        offset = page.locator(".page-opening").evaluate("""e=>{
                            const h=e.querySelector('h1'), s=getComputedStyle(e);
                            return h.getBoundingClientRect().top-e.getBoundingClientRect().top-parseFloat(s.paddingTop);
                        }""")
                        self.assertAlmostEqual(offset, standard, delta=.5,
                            msg=f"{path}: redundant Back row adds {offset-standard}px before the heading")
                        back = page.get_by_role("link", name="Back to selected work", exact=True)
                        expect(back).to_have_count(1)
                        expect(back).to_have_attribute("href", "/work/")
                        self.assertEqual(set(back.get_attribute("class").split()), {"back-link", "text-action"})
                        self.assertTrue(back.evaluate("""e=>{
                            const reading=document.querySelector('.reading-layout');
                            return Boolean(reading.compareDocumentPosition(e)&Node.DOCUMENT_POSITION_FOLLOWING)
                                && !reading.contains(e) && e.getBoundingClientRect().top>=reading.getBoundingClientRect().bottom;
                        }"""), "Back link belongs below the complete reading layout")
                        breadcrumb = page.get_by_role("navigation", name="Breadcrumb", exact=True)
                        expect(breadcrumb.get_by_role("link", name="Work", exact=True)).to_have_attribute("href", "/work/")
                        self.assertEqual(breadcrumb.locator('[aria-current="page"]').inner_text(),
                                         page.locator("main h1").inner_text())
                        experience = page.get_by_role("link", name="Professional experience", exact=True)
                        expect(experience).to_have_count(1)
                        expect(experience).to_have_attribute("href", "https://www.linkedin.com/in/snarayanan-dev/details/experience/")
                        self.assertGreaterEqual(back.bounding_box()["height"], 44)
                        # Native tab order must reach the relocated real anchor.
                        page.locator(".reading-layout a[href]").last.focus()
                        page.keyboard.press("Tab")
                        expect(back).to_be_focused()
                        self.assertNotEqual(back.evaluate("e=>getComputedStyle(e).outlineStyle"), "none")
                        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1,
                                             "Overview content must reflow without horizontal document scrolling")
                        page.keyboard.press("Enter")
                        page.wait_for_url(BASE + "/work/")


    def test_phone_original_archive_copy_never_shrinks_below_one_rem(self):
        archive = json.loads((Path(__file__).resolve().parents[1] /
                              "src/data/portfolio-archive.json").read_text())
        groups = {
            "/research/": (("publications", "[data-publication]", 3),),
            "/projects/": (("projects", "[data-project]", 10),),
            "/community/": (("volunteering", "[data-volunteer]", 6),
                             ("recommendations", "[data-recommendation]", 8)),
        }
        for width, javascript, default_font in (
            (320, True, 16), (390, True, 16), (600, True, 16),
            (390, False, 16), (320, True, 24), (320, False, 32),
        ):
            with self.reading_page(width, javascript, default_font) as page:
                for path, sections in groups.items():
                    with self.subTest(path=path, width=width, javascript=javascript, default_font=default_font):
                        self.visit(page, path)
                        self.assertEqual(page.locator("html").evaluate(
                            "e=>parseFloat(getComputedStyle(e).fontSize)"), default_font)
                        for key, selector, count in sections:
                            self.assertEqual(len(archive[key]), count)
                            records = page.locator(selector)
                            expect(records).to_have_count(count)
                            for index, record in enumerate(archive[key]):
                                entry = records.nth(index)
                                expect(entry).to_have_attribute("id", record["id"])
                                # Keep stable disclosure identities: don't iterate a changing :not([open]) locator.
                                disclosures = entry.locator("details")
                                expected_details = 1 if key in ("publications", "projects") or len(record["paragraphs"]) > 1 else 0
                                expect(disclosures).to_have_count(expected_details)
                                for disclosure in disclosures.all():
                                    if disclosure.get_attribute("open") is None:
                                        disclosure.locator("summary").focus()
                                        page.keyboard.press("Enter")
                                    expect(disclosure).to_have_attribute("open", "")
                                if key == "recommendations":
                                    paragraphs = entry.locator("blockquote p")
                                elif key == "volunteering":
                                    paragraphs = entry.locator(".entry-intro, .detail-body p")
                                else:
                                    paragraphs = entry.locator(".detail-body p")
                                originals = list(record["paragraphs"])
                                if key == "projects" and record["contributors"]:
                                    originals.append("Collaborators include " + ", ".join(record["contributors"]) + ".")
                                expect(paragraphs).to_have_count(len(originals))
                                for paragraph, original in zip(paragraphs.all(), originals):
                                    expect(paragraph).to_be_visible()
                                    # Recover original TeX from KaTeX annotations; compare the exact abstract, not duplicated visual/MathML text.
                                    rendered = paragraph.evaluate("""e=>{
                                        const copy=e.cloneNode(true);
                                        copy.querySelectorAll('.katex').forEach(math=>math.replaceWith('$'+math.querySelector('annotation').textContent+'$'));
                                        return copy.textContent.replace(/\\s+/g,' ').trim();
                                    }""")
                                    self.assertEqual(rendered, " ".join(original.split()))
                                # Dates/status/source links remain compact metadata, not body copy.
                                if key == "publications":
                                    expect(entry.locator(".publication-status")).to_have_text(record["status"])
                                    self.assertIn(record["date"], entry.locator(".publication-meta").inner_text())
                                source = (record.get("url") or record["source"]) if key == "recommendations" else record["source"]
                                self.assertGreater(entry.locator('a[href="' + source + '"]').count(), 0)
                        copy = page.locator("main .entry-intro, main .detail-body, main .detail-body p, main .recommendation-entry blockquote, main .recommendation-entry blockquote p")
                        self.assertGreater(copy.count(), 0, "The archive must contain real reading copy")
                        sizes = copy.evaluate_all("nodes=>nodes.map(e=>parseFloat(getComputedStyle(e).fontSize))")
                        self.assertGreaterEqual(min(sizes), default_font,
                            f"{path}: original reading copy falls to {min(sizes)}px; 1rem is {default_font}px")
                        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1,
                                             "Open original content must reflow without horizontal document scrolling")


if __name__ == "__main__":
    unittest.main(verbosity=2)
