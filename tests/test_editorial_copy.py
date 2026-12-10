"""Public copy must read as a portfolio, not an imported-profile report."""
import json
import os
import re
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import urlopen

from test_navigation import EXISTING_ROUTES

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")
ROOT = Path(__file__).resolve().parents[1]
APPROVED_LINK = "https://www.linkedin.com/in/snarayanan-dev/"
APPROVED_LABELS = ("LinkedIn", "LinkedIn profile", "LinkedIn profile of Naren Srini")
APPROVED_DESCRIPTION = (
    "Connect with Naren Srini about AI research and engineering roles, "
    "collaboration, and public projects through LinkedIn or GitHub."
)
APPROVED_CONNECT_METADATA = (
    ("name", "description", APPROVED_DESCRIPTION),
    ("property", "og:description", APPROVED_DESCRIPTION),
    ("name", "twitter:description", APPROVED_DESCRIPTION),
)
FORBIDDEN = re.compile(
    r"\blinkedin\b|\bsource boundary\b|\bproduct account supplied\b|"
    r"\bmy supplied\b|\bsupplied profile\b|\breproduced from my\b|"
    r"\bno public paper link supplied\b|\bsource:\s*first-person\b|"
    r"\bfull supplied abstract\b", re.I
)


class PublicCopy(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ignored = 0
        self.copy = []
        self.profile_links = []
        self.entries = []  # (copy fragment, anchor href or None, meta key or None)
        self.anchor = None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag in ("script", "style"):
            self.ignored += 1
        if self.ignored:
            return
        if tag == "a":
            href = values.get("href") or ""
            host = urlparse(href).hostname or ""
            if host == "linkedin.com" or host.endswith(".linkedin.com"):
                self.profile_links.append(href)
            self.anchor = href
        for key in ("aria-label", "alt", "title"):
            if values.get(key):
                value = values[key]
                self.copy.append(value)
                self.entries.append((value, self.anchor if tag == "a" and key != "alt" else None, None))
        if tag == "meta" and (values.get("name") or values.get("property")) in (
            "description", "og:description", "twitter:description", "og:title", "twitter:title"
        ):
            value = values.get("content", "")
            self.copy.append(value)
            meta_key = ("name", values["name"]) if values.get("name") else ("property", values["property"])
            self.entries.append((value, None, meta_key))

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.ignored -= 1
        if tag == "a":
            self.anchor = None

    def handle_data(self, data):
        if not self.ignored:
            self.copy.append(data)
            self.entries.append((data, self.anchor, None))


def pages():
    result = {}
    for route in [*EXISTING_ROUTES, "/404.html"]:
        try:
            response = urlopen(BASE + route, timeout=15)
        except HTTPError as error:
            if route != "/404.html" or error.code != 404:
                raise
            response = error
        parser = PublicCopy()
        with response:
            parser.feed(response.read().decode("utf-8"))
        result[route] = parser
    return result


def source_label_findings(route, parsed):
    fragments = []
    for value, anchor_href, meta_key in parsed.entries:
        if ((anchor_href == APPROVED_LINK and value.strip() in APPROVED_LABELS)
            or (route == "/connect/" and meta_key is not None
                and (*meta_key, value) in APPROVED_CONNECT_METADATA)):
            # Exact approved anchor labels or enumerated Connect description fields.
            value = re.sub(r"\blinkedin\b", "approved-profile-destination", value, flags=re.I)
        fragments.append(value)
    text = " ".join(" ".join(fragments).split())
    return [
        {"route": route, "copy": text[max(0, match.start()-45):match.end()+65]}
        for match in FORBIDDEN.finditer(text)
    ]


class EditorialCopyTests(unittest.TestCase):
    def test_approved_connect_link_and_exact_destination_description_pass(self):
        parsed = PublicCopy()
        parsed.feed('''<meta name="description" content="Connect with Naren Srini about AI research and engineering roles, collaboration, and public projects through LinkedIn or GitHub.">
            <a href="https://www.linkedin.com/in/snarayanan-dev/" aria-label="LinkedIn profile of Naren Srini" title="LinkedIn profile"><span>LinkedIn</span></a>''')
        self.assertEqual(source_label_findings("/connect/", parsed), [])

    def test_approved_profile_labels_on_footer_and_about_and_exact_connect_metadata_pass(self):
        for route, html in [
            ("/", '<a href="https://www.linkedin.com/in/snarayanan-dev/" aria-label="LinkedIn profile of Naren Srini">LinkedIn</a>'),
            ("/about/", '<a href="https://www.linkedin.com/in/snarayanan-dev/">LinkedIn <svg aria-hidden="true"></svg></a>'),
            ("/connect/", '<meta property="og:description" content="' + APPROVED_DESCRIPTION + '">'),
            ("/connect/", '<meta name="twitter:description" content="' + APPROVED_DESCRIPTION + '">'),
        ]:
            with self.subTest(route=route, html=html):
                parsed = PublicCopy()
                parsed.feed(html)
                self.assertEqual(source_label_findings(route, parsed), [], html)

    def assert_rejected_linkedin(self, route, html):
        parsed = PublicCopy()
        parsed.feed(html)
        self.assertTrue(source_label_findings(route, parsed), html)

    def test_plain_text_linkedin_source_is_rejected_even_beside_approved_link(self):
        self.assert_rejected_linkedin(
            "/about/", '<a href="' + APPROVED_LINK + '">LinkedIn</a><p>Source: LinkedIn</p>')

    def test_other_linkedin_url_with_same_branded_label_is_rejected(self):
        self.assert_rejected_linkedin(
            "/connect/", '<a href="https://www.linkedin.com/in/someone-else/" '
            'aria-label="LinkedIn profile of Naren Srini" title="LinkedIn profile">LinkedIn</a>')

    def test_unlisted_description_with_linkedin_is_rejected(self):
        self.assert_rejected_linkedin(
            "/connect/", '<meta name="description" content="Source: LinkedIn">'
            '<a href="' + APPROVED_LINK + '">LinkedIn</a>')

    def test_other_linkedin_labels_and_metadata_fields_are_rejected(self):
        for route, html in [
            ("/connect/", '<a href="' + APPROVED_LINK + '">LinkedIn source</a>'),
            ("/", '<span aria-label="LinkedIn profile of Naren Srini">Profile</span>'),
            ("/connect/", '<meta property="og:title" content="' + APPROVED_DESCRIPTION + '">'),
        ]:
            with self.subTest(route=route, html=html):
                self.assert_rejected_linkedin(route, html)

    def test_public_copy_has_no_platform_source_labels_or_import_scaffolding(self):
        findings = []
        for route, parsed in pages().items():
            findings.extend(source_label_findings(route, parsed))
        self.assertEqual(findings, [], json.dumps(findings, indent=2, ensure_ascii=False))

    def test_record_metadata_does_not_need_redundant_reading_instructions(self):
        phrases = {
            "/credentials/": "Completion dates and any expiration status are shown below",
            "/work/products/advisor-underwriting/": "More about my work:",
            "/work/products/group-benefits/": "More about my work:",
            "/work/products/voice-bot/": "More about my work:",
            "/experience/": "These roles show the technical work, decisions and outcomes along the way.",
            "/404.html": "Browse selected work to continue.",
            "/": "Static by design. Built with Astro.",
        }
        current = pages()
        for route, phrase in phrases.items():
            with self.subTest(route=route):
                self.assertNotIn(phrase, " ".join(" ".join(current[route].copy).split()))

    def test_existing_professional_and_author_links_remain_intact(self):
        baseline = json.loads((ROOT / "tests/fixtures/editorial-links.json").read_text())
        current = pages()
        self.assertEqual(set(current), set(baseline))
        for route, expected in baseline.items():
            with self.subTest(route=route):
                self.assertEqual(Counter(current[route].profile_links), Counter(expected))


if __name__ == "__main__":
    unittest.main()
