"""Search layout and recovery in installed Chrome, without changing preferences via CSS."""
import json
import os
from pathlib import Path
import unittest

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4326").rstrip("/")


class SearchRecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def open_search(self, width=1440, font=16):
        context = self.browser.new_context(
            viewport={"width": width, "height": 1000}, reduced_motion="reduce"
        )
        self.addCleanup(context.close)
        page = context.new_page()
        if os.environ.get("SEARCH_EVIDENCE") and (width, font) == (1440, 16):
            directory = Path(os.environ["SEARCH_EVIDENCE"])
            directory.mkdir(parents=True, exist_ok=True)
            context.tracing.start(screenshots=True, snapshots=True, sources=False)
            self.addCleanup(context.tracing.stop, path=str(directory / f"{self._testMethodName}.zip"))
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        session = context.new_cdp_session(page)
        session.send("Page.enable")
        session.send("Page.setFontSizes", {"fontSizes": {"standard": font, "fixed": font}})
        page.set_content('<p style="font-size:medium">Preference calibration</p>')
        self.assertEqual(page.locator("p").evaluate("e => parseFloat(getComputedStyle(e).fontSize)"), font)
        response = page.goto(BASE + "/search/", wait_until="networkidle")
        self.assertEqual(response.status, 200)
        page.evaluate("document.fonts.ready")
        self.assertEqual(page.locator("html").evaluate("e => parseFloat(getComputedStyle(e).fontSize)"), font)
        self.assertEqual(page.locator("body").evaluate("e => parseFloat(getComputedStyle(e).fontSize)"), font)
        expect(page.get_by_role("button", name="Search", exact=True)).to_have_count(1)
        expect(page.get_by_label("Search public work", exact=True)).to_have_count(1)
        return page, errors

    def assert_readable_layout(self, page):
        metrics = page.locator("#work-search button").evaluate("""e => {
          const range = document.createRange(); range.selectNodeContents(e);
          const box = e.getBoundingClientRect();
          return {lines: [...new Set([...range.getClientRects()].filter(r=>r.width).map(r=>r.top))].length,
            height: box.height, width: box.width, label: e.textContent.trim(),
            overflow: Math.max(0, document.documentElement.scrollWidth-innerWidth)};
        }""")
        self.assertEqual(metrics["label"], "Search")
        self.assertEqual(metrics["lines"], 1, f"Search label fragmented: {metrics}")
        self.assertGreaterEqual(metrics["height"], 48)
        self.assertLessEqual(metrics["overflow"], 1, metrics)
        # Ordinary words must remain intact, rather than passing only because
        # overflow-wrap:anywhere chopped the page's actual prose into pieces.
        fragments = page.locator("main p").evaluate_all("""paragraphs => {
          const broken=[];
          for(const p of paragraphs){
            const walker=document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
            while(walker.nextNode()){
              const node=walker.currentNode;
              for(const match of node.textContent.matchAll(/[A-Za-z]{4,}/g)){
                const range=document.createRange(); range.setStart(node,match.index);
                range.setEnd(node,match.index+match[0].length);
                if(new Set([...range.getClientRects()].filter(r=>r.width).map(r=>r.top)).size>1)
                  broken.push(match[0]);
              }
            }
          }
          return broken;
        }""")
        self.assertEqual(fragments, [], f"Body words fragmented: {fragments}")
        return metrics

    def test_short_search_label_remains_one_line_at_reader_preferences(self):
        observations = []
        for width in [1440, 390, 768]:
            for font in [16, 24, 32]:
                with self.subTest(width=width, default_font=font):
                    page, errors = self.open_search(width, font)
                    metrics = self.assert_readable_layout(page)
                    observations.append({"viewport": width, "font": font, **metrics})
                    self.assertEqual(errors, [])
                    if os.environ.get("SEARCH_EVIDENCE"):
                        directory = Path(os.environ["SEARCH_EVIDENCE"])
                        directory.mkdir(parents=True, exist_ok=True)
                        if (width, font) in [(1440, 16), (390, 32), (768, 24)]:
                            page.screenshot(path=str(directory / f"layout-{width}-{font}.png"), full_page=True)
        print("Search layout observations:", json.dumps(observations))

    def test_no_results_offers_keyboard_recovery_and_clears_on_new_states(self):
        for width in [1440, 390, 768]:
            for font in [16, 24, 32]:
                with self.subTest(width=width, default_font=font):
                    page, errors = self.open_search(width, font)
                    field = page.get_by_label("Search public work", exact=True)
                    status = page.get_by_role("status")
                    recovery = status.get_by_role("link", name="browse selected work", exact=True)
                    expect(status).to_have_attribute("aria-live", "polite")
                    expect(status).to_have_text("Enter a topic to begin.")
                    field.fill("xyznoresult987")
                    field.press("Enter")
                    expect(status).to_have_text("No matches. Try another term or browse selected work.")
                    expect(page.locator("#search-results li")).to_have_count(0)
                    expect(recovery).to_have_count(1, timeout=2000)
                    expect(recovery).to_have_attribute("href", "/work/")
                    self.assert_readable_layout(page)

                    field.fill("observability")
                    field.press("Enter")
                    expect(page.locator("#search-results a").first).to_be_visible()
                    expect(status).to_contain_text("result")
                    expect(recovery).to_have_count(0)
                    self.assert_readable_layout(page)
                    field.focus()
                    field.press("Tab")
                    expect(page.get_by_role("button", name="Search", exact=True)).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator("#search-results a").first).to_be_focused()
                    result_path = page.locator("#search-results a").first.get_attribute("href")
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(BASE + result_path)
                    page.goto(BASE + "/search/", wait_until="networkidle")

                    field.fill("xyznoresult987")
                    field.press("Enter")
                    expect(recovery).to_have_count(1)
                    field.fill("   ")
                    field.press("Enter")
                    expect(status).to_have_text("Enter a topic to begin.")
                    expect(recovery).to_have_count(0)
                    expect(page.locator("#search-results li")).to_have_count(0)

                    field.fill("xyznoresult987")
                    field.press("Enter")
                    expect(recovery).to_have_count(1)
                    field.focus()
                    field.press("Tab")
                    page.keyboard.press("Tab")
                    expect(recovery).to_be_focused()
                    focus_bounds = recovery.evaluate("""e => ({
                      top:Math.min(...[...e.getClientRects()].map(r=>r.top)),
                      bottom:Math.max(...[...e.getClientRects()].map(r=>r.bottom)),
                      header:document.querySelector('.site-header').getBoundingClientRect().bottom,
                      viewport:innerHeight
                    })""")
                    self.assertGreaterEqual(focus_bounds["top"], focus_bounds["header"] + 7, f"Sticky header masks focused recovery: {focus_bounds}")
                    self.assertLessEqual(focus_bounds["bottom"], focus_bounds["viewport"] - 7, focus_bounds)
                    if os.environ.get("SEARCH_EVIDENCE") and (width, font) in [(1440, 16), (390, 32)]:
                        directory = Path(os.environ["SEARCH_EVIDENCE"])
                        directory.mkdir(parents=True, exist_ok=True)
                        # Capture the actual focused viewport before a full-page
                        # screenshot can disturb Chrome's scroll restoration.
                        page.screenshot(path=str(directory / f"recovery-viewport-{width}-{font}.png"))
                        print("Recovery focus geometry:", json.dumps(focus_bounds))
                        page.screenshot(path=str(directory / f"recovery-{width}-{font}.png"), full_page=True)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(BASE + "/work/")
                    expect(page.locator("main h1")).to_have_text("Work")
                    self.assertEqual(errors, [])

    def test_loading_clears_old_recovery_and_latest_submission_wins(self):
        page, errors = self.open_search()
        field = page.get_by_label("Search public work", exact=True)
        status = page.get_by_role("status")
        recovery = status.get_by_role("link", name="browse selected work", exact=True)
        for first, latest, expected in [
            ("xyznoresult987", "", "empty"),
            ("xyznoresult987", "observability", "results"),
            ("observability", "xyznoresult987", "none"),
        ]:
            with self.subTest(first=first, latest=latest):
                field.fill("xyznoresult987")
                field.press("Enter")
                expect(recovery).to_have_count(1)
                # Real form submissions in one browser task exercise the
                # application's existing async request-ID guard, without a
                # replacement index or manufactured search responses.
                immediate = page.evaluate("""({first, latest}) => {
                  const input=document.querySelector('#search-query');
                  const form=document.querySelector('#work-search');
                  const status=document.querySelector('#search-status');
                  input.value=first; form.requestSubmit();
                  const loading={text:status.textContent, links:status.querySelectorAll('a').length};
                  input.value=latest; form.requestSubmit();
                  return loading;
                }""", {"first": first, "latest": latest})
                self.assertEqual(immediate, {"text": "Searching…", "links": 0})
                if expected == "empty":
                    expect(status).to_have_text("Enter a topic to begin.")
                    expect(page.locator("#search-results li")).to_have_count(0)
                    expect(recovery).to_have_count(0)
                elif expected == "results":
                    expect(page.locator("#search-results a").first).to_be_visible()
                    expect(status).to_contain_text("result")
                    expect(recovery).to_have_count(0)
                else:
                    expect(status).to_have_text("No matches. Try another term or browse selected work.")
                    expect(page.locator("#search-results li")).to_have_count(0)
                    expect(recovery).to_have_count(1)

        field.fill('<img src=x onerror="window.__searchInjected=true">xyznoresult987')
        field.press("Enter")
        expect(status).not_to_have_text("Searching…")
        self.assertIsNone(page.evaluate("window.__searchInjected"))
        expect(page.locator("#search-results img, #search-status img")).to_have_count(0)
        expect(page.locator("#search-results script, #search-status script")).to_have_count(0)
        self.assertEqual(errors, [])

    @unittest.skipUnless(os.environ.get("SEARCH_REQUIRE_PAGEFIND") == "1", "Production Pagefind verification is opt-in")
    def test_production_search_uses_real_pagefind(self):
        page, errors = self.open_search()
        responses = []
        page.on("response", lambda response: responses.append({"url": response.url, "status": response.status}) if "/pagefind/" in response.url else None)
        field = page.get_by_label("Search public work", exact=True)
        field.fill("observability")
        field.press("Enter")
        status = page.get_by_role("status")
        expect(page.locator("#search-results a").first).to_be_visible()
        expect(status).not_to_contain_text("local profile matches")
        count = page.locator("#search-results li").count()
        expect(status).to_have_text(f"{count} {'result' if count == 1 else 'results'}.")
        self.assertTrue(any("/pagefind/pagefind.js" in r["url"] and r["status"] == 200 for r in responses), responses)
        self.assertTrue(all(r["status"] == 200 for r in responses), responses)
        for link in page.locator("#search-results a").all():
            self.assertTrue(link.get_attribute("href").startswith("/"))
        self.assertEqual(errors, [])
        print("Chrome:", self.browser.version, "Pagefind responses:", json.dumps(responses), "results:", count)


if __name__ == "__main__":
    unittest.main()
