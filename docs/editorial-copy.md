# Portfolio editorial copy

## Public voice

The portfolio speaks in Naren's own voice. Public labels and descriptions should not read like an import report or repeatedly name the platform used to collect profile material.

Use contextual actions such as **More about this work**, **Professional experience**, **Research record** and **About [collaborator]**. The home hiring action is **Discuss a role**; the public contact action is **Connect**. Original destinations remain intact.

This policy applies to shared navigation/footer text, body copy, closed disclosures, product dialogs and full-page fallbacks, accessible labels, and page/social descriptions. Internal evidence records and actual hyperlink destinations are not rewritten to disguise their origin.

## Facts and provenance

- Keep recommendation quotations verbatim, including dates and working relationships.
- Keep research submission status, reported-result qualifiers, evaluation scope and team attribution.
- Do not turn broader employment methods or metrics into product-specific claims.
- Keep original credential issuer values in the authoritative data. The public rendering omits the three standalone platform-name issuer lines rather than replacing them with a fictional provider. Credential titles, dates, expiry status and existing verification links remain.
- Keep internal provenance documents and the approved source archive.

## Verification

`tests/test_editorial_copy.py` audits all 19 HTML routes, including the error page. It parses public text, closed content, accessible labels and description metadata while excluding script/style source. A per-route multiset comparison proves that all 77 existing professional-profile, collaborator and credential-link occurrences retain their exact destinations.

The broader profile tests verify the supplied paragraphs and recommendation quotations, 13 career roles, 10 projects, 6 volunteering roles, 8 visible recommendations, 20 credentials and the unchanged submission status.

Five real production-preview captures cover desktop volunteering, a dark phone recommendation, enlarged Contact text at 320px with a 32px browser default, a dark phone product overview, and the hiring-conversation CTA. Capture metadata records HTTP 200, zero document overflow and no page errors for all five. Each crop retains its full-page source image and measured bounds in `.impeccable/review/editorial-copy/`.

Commands:

```sh
pnpm lint
node --test tests/*.test.mjs
pnpm build
python3 scripts/check_internal_links.py
PORTFOLIO_URL=http://127.0.0.1:4325 /Users/srinnar/.hermes/tools/frontend-playwright/bin/python -m unittest discover -s tests -p 'test_*.py' -q
git diff --check
```

The local gate passed: ESLint, 30 Node tests, the production build/typecheck, 80 distinct internal link targets with none broken, and all 94 Python regression tests. The two editorial HTTP tests were rerun successfully after moving their link baseline into the versionable `tests/fixtures/editorial-links.json` fixture (rather than relying on an ignored review artifact).

These are local browser/build checks, not a physical-device or accessibility certification. No new publication is implied by this editorial pass.
