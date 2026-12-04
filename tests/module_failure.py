"""Test-only all-module failure, including Astro's inlined production modules.

Only the intercepted document receives a stricter CSP. Its actual inline classic
bootstrap scripts remain hash-allowed; external and inline modules do not. This
is deliberately an ALL-module failure, not a single-controller network failure.
"""
import base64
import hashlib
from html.parser import HTMLParser
import re
from urllib.parse import urljoin

from playwright.sync_api import expect


class _Scripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.scripts = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.current = {"attributes": dict(attrs), "text": ""}

    def handle_data(self, data):
        if self.current is not None:
            self.current["text"] += data

    def handle_endtag(self, tag):
        if tag == "script" and self.current is not None:
            self.scripts.append(self.current)
            self.current = None


def _hash(text):
    # HTML parsing normalizes source newlines before CSP hashes are checked.
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return "'sha256-" + base64.b64encode(hashlib.sha256(normalized.encode()).digest()).decode() + "'"


class AllModuleFailure:
    def __init__(self, page, url):
        self.page = page
        self.url = url
        self.documents = []
        page.add_init_script("""window.__allModuleFailureViolations = [];
            addEventListener('securitypolicyviolation', event => {
                if (event.effectiveDirective === 'script-src-elem') {
                    window.__allModuleFailureViolations.push({
                        blockedURI: event.blockedURI,
                        disposition: event.disposition
                    });
                }
            });""")
        page.route(url, self._restrict_document)

    def _restrict_document(self, route):
        if route.request.resource_type != "document":
            route.continue_()
            return
        response = route.fetch()
        parser = _Scripts()
        parser.feed(response.text())
        classics = [script for script in parser.scripts if script["attributes"].get("type", "").lower()
                    in ("", "text/javascript", "application/javascript")]
        modules = [script for script in parser.scripts if script["attributes"].get("type", "").lower() == "module"]
        assert classics, "Expected the real classic bootstrap; do not silently test JavaScript disabled"
        assert all(not script["attributes"].get("src") for script in classics), "External classics need an explicit failure policy"
        assert modules, "Expected actual module markup in the intercepted document"
        hashes = sorted({_hash(script["text"]) for script in classics})
        assert all(_hash(script["text"]) not in hashes for script in modules if not script["attributes"].get("src"))
        policy = "script-src " + " ".join(hashes)
        headers = dict(response.headers)
        # Multiple enforced policies intersect; never replace/relax an app CSP.
        existing = headers.get("content-security-policy")
        headers["content-security-policy"] = (existing + ", " if existing else "") + policy
        self.documents.append({"url": response.url, "classic_hashes": hashes, "modules": modules, "policy": policy})
        route.fulfill(response=response, headers=headers)

    def assert_applied(self, case):
        case.assertEqual(len(self.documents), 1, "The actual navigation document must receive the failure CSP")
        document = self.documents[0]
        violations = self.page.evaluate("window.__allModuleFailureViolations")
        blocked = {event["blockedURI"] for event in violations if event["disposition"] == "enforce"}
        case.assertTrue(blocked, "Prove enforced module blocking, not merely absent ready markers")
        for module in document["modules"]:
            source = module["attributes"].get("src")
            case.assertIn(urljoin(document["url"], source) if source else "inline", blocked)
        # The classic bootstrap must execute, and its load fallback must release
        # the pending mobile shell even though the navigation module never runs.
        expect(self.page.locator("html")).to_have_attribute("data-theme", re.compile("^(light|dark)$"))
        expect(self.page.locator("[data-navigation-pending]")).to_have_count(0)
        expect(self.page.locator("[data-navigation-ready]")).to_have_count(0)
